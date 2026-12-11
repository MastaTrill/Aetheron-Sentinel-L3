// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../contracts/AetheronBridge.sol";
import "@openzeppelin/contracts/token/ERC20/ERC20.sol";

contract MockToken is ERC20 {
    constructor() ERC20("Mock", "MOCK") {
        _mint(msg.sender, 1_000_000 ether);
    }
}

contract AetheronBridgeUnbridgeTest is Test {
    AetheronBridge bridge;
    MockToken token;
    address owner = address(0xA11CE);
    address relayer;
    uint256 relayerPk = 0xA11CE;
    address user = address(0xCAFE);
    address recipient = address(0xBEEF);

    bytes32 transferId = keccak256("test-transfer-1");
    uint256 amount = 100 ether;
    uint256 deadline;

    function setUp() public {
        relayer = vm.addr(relayerPk);

        vm.startPrank(owner);
        bridge = new AetheronBridge(owner);
        bridge.setRelayer(relayer, true);
        token = new MockToken();
        bridge.setTokenSupport(address(token), true);
        vm.stopPrank();

        // Fund the bridge so it can release
        token.transfer(address(bridge), amount * 2);

        // Populate the transfer record (test helper)
        bridge.setTransferForTest(transferId, user, recipient, amount, address(token));

        deadline = block.timestamp + 1 hours;
    }

    function _domainSeparator() internal view returns (bytes32) {
        return keccak256(
            abi.encode(
                keccak256("EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"),
                keccak256(bytes("AetheronBridge")),
                keccak256(bytes("1")),
                block.chainid,
                address(bridge)
            )
        );
    }

    function _sign(
        bytes32 _transferId,
        address _recipient,
        uint256 _amount,
        address _token,
        uint256 _deadline
    ) internal view returns (bytes memory) {
        bytes32 structHash = keccak256(
            abi.encode(
                bridge.UNBRIDGE_TYPEHASH(),
                _transferId,
                _recipient,
                _amount,
                _token,
                _deadline
            )
        );
        bytes32 digest = keccak256(abi.encodePacked("\x19\x01", _domainSeparator(), structHash));
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(relayerPk, digest);
        return abi.encodePacked(r, s, v);
    }

    function testHappyPath() public {
        bytes memory sig = _sign(transferId, recipient, amount, address(token), deadline);

        uint256 balBefore = token.balanceOf(recipient);
        bridge.unbridgeTokens(transferId, recipient, amount, address(token), deadline, sig);
        uint256 balAfter = token.balanceOf(recipient);

        assertEq(balAfter - balBefore, amount);
        assertTrue(bridge.transfers(transferId).completed);
    }

    function testRejectsHighS() public {
        bytes memory sig = _sign(transferId, recipient, amount, address(token), deadline);

        (uint8 v, bytes32 r, bytes32 s) = _split(sig);
        uint256 N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141;
        bytes32 highS = bytes32(N - uint256(s));
        uint8 highV = v == 27 ? 28 : 27;
        bytes memory malleable = abi.encodePacked(r, highS, highV);

        vm.expectRevert(); // ECDSA: invalid signature 's' value
        bridge.unbridgeTokens(transferId, recipient, amount, address(token), deadline, malleable);
    }

    function testRejectsParameterMismatch() public {
        bytes memory sig = _sign(transferId, recipient, amount, address(token), deadline);

        vm.expectRevert("amount mismatch");
        bridge.unbridgeTokens(transferId, recipient, amount + 1, address(token), deadline, sig);

        vm.expectRevert("recipient mismatch");
        bridge.unbridgeTokens(transferId, address(0xDEAD), amount, address(token), deadline, sig);

        vm.expectRevert("token mismatch");
        bridge.unbridgeTokens(transferId, recipient, amount, address(0xDEAD), deadline, sig);
    }

    function testRejectsExpired() public {
        bytes memory sig = _sign(transferId, recipient, amount, address(token), deadline);
        vm.warp(deadline + 1);
        vm.expectRevert("expired");
        bridge.unbridgeTokens(transferId, recipient, amount, address(token), deadline, sig);
    }

    function _split(bytes memory sig) internal pure returns (uint8 v, bytes32 r, bytes32 s) {
        assembly {
            r := mload(add(sig, 32))
            s := mload(add(sig, 64))
            v := byte(0, mload(add(sig, 96)))
        }
    }
}
