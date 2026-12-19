import { expect } from 'chai';
import { network } from 'hardhat';

describe('Sentinel code-scanning batch', function () {
  let ethers, owner, other;
  before(async function () {
    ({ ethers } = await network.getOrCreate());
    [owner, other] = await ethers.getSigners();
  });
  it('authorizes deployer as Helium reporter (#107)', async function () {
    const F = await ethers.getContractFactory('SentinelHeliumMonitor');
    const c = await F.deploy();
    expect(await c.authorizedReporters(owner.address)).to.equal(true);
    expect(await c.authorizedReporters(other.address)).to.equal(false);
  });
  it('initializes falsePositiveRate and totalYieldGenerated (#105, #106)', async function () {
    const Q = await ethers.getContractFactory('SentinelQuantumGuard');
    const q = await Q.deploy(owner.address);
    expect(await q.falsePositiveRate()).to.equal(0n);
    const Y = await ethers.getContractFactory('SentinelYieldMaximizer');
    const y = await Y.deploy(owner.address);
    expect(await y.totalYieldGenerated()).to.equal(0n);
  });
});
