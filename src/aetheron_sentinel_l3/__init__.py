from typing import TYPE_CHECKING

from .calibration import AdaptiveCalibrator, ThresholdConfig
from .execution import ActionExecutor, ExecutionResult, OnChainAdapter, OperationReceipt, RuleBasedOnChainAdapter
from .governance import CalibrationRecord, CryptoAgilityRule, DriftAlarm, ExecutionFailureAlarm, GovernanceRegistry
from .interceptor import InterceptorDecision, LiquidityRiskInput, PolicyProfile, SentinelInterceptor
from .pq_backend import MockDilithiumBackend, PQBackend, RealDilithiumBackend
from .rpc_adapter import (
    ChainEndpointStatus,
    JsonRpcAdapterConfig,
    JsonRpcAdapterError,
    JsonRpcOnChainAdapter,
    LocalTestnetRpcServer,
    RpcResponseError,
    RpcSubmissionError,
    RpcTransportError,
)
from .policy import PolicyEngine, PolicyResult
from .policy_pack import PolicyPack, PolicyPackManager
from .simulation import AdversarialSimulator, SimulationMetrics, TournamentKPI
from .staging import StagingWindowReport, StagingWindowRunner
from .state import InMemoryStateBackend, RedisStateBackend, StateBackend
from .telemetry import AuditEvent, AuditSink, InMemoryAuditSink

if TYPE_CHECKING:
    from .unum_attestation import UnumAttestationAdapter


def __getattr__(name: str):
    # UnumAttestationAdapter depends on eth_account, which is optional and
    # not installed in every environment. Load it lazily so importing the
    # package does not require eth_account; accessing the adapter still
    # works (and surfaces the ImportError) when it is used.
    if name == "UnumAttestationAdapter":
        from .unum_attestation import UnumAttestationAdapter

        return UnumAttestationAdapter
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted([*globals(), "UnumAttestationAdapter"])
