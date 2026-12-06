"""STEP-050 governed trust-root rotation, recovery, and fork preservation.

The genesis policy is provisioned out of band. Thresholds express configured
authorization rules; they do not prove signer independence or legitimacy.
"""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass
from enum import Enum
from typing import Mapping
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

def _canonical(value: object) -> bytes:
    return (json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\\n").encode("utf-8")

def _valid_key(value: str) -> bool:
    return isinstance(value,str) and len(value)==64 and all(c in "0123456789abcdef" for c in value)

def _valid_signature(value: str) -> bool:
    return isinstance(value,str) and len(value)==128 and all(c in "0123456789abcdef" for c in value)

def _validate_keyset(keys: tuple[tuple[str,str],...], threshold: int, label: str) -> None:
    ids=[x[0] for x in keys]; values=[x[1] for x in keys]
    if not keys or len(set(ids))!=len(ids) or len(set(values))!=len(values):
        raise ValueError(f"{label} keys must be non-empty and unique by ID and public key.")
    if not 1<=threshold<=len(keys) or any(not i.strip() or not _valid_key(v) for i,v in keys):
        raise ValueError(f"{label} threshold or Ed25519 public key is invalid.")

@dataclass(frozen=True,slots=True)
class TrustRootPolicy:
    authority_id: str
    epoch: int
    root_keys: tuple[tuple[str,str],...]
    root_threshold: int
    recovery_keys: tuple[tuple[str,str],...]
    recovery_threshold: int

    def __post_init__(self)->None:
        if not self.authority_id.strip() or self.epoch<1:
            raise ValueError("Authority ID and positive root epoch are required.")
        _validate_keyset(self.root_keys,self.root_threshold,"Root")
        _validate_keyset(self.recovery_keys,self.recovery_threshold,"Recovery")
        if set(dict(self.root_keys)) & set(dict(self.recovery_keys)) or set(v for _,v in self.root_keys) & set(v for _,v in self.recovery_keys):
            raise ValueError("Root and recovery key sets must be distinct.")

class RootTransitionKind(str,Enum):
    ROTATION="ROTATION"
    RECOVERY="RECOVERY"

@dataclass(frozen=True,slots=True)
class RootSignature:
    signer_id: str
    signature_hex: str

@dataclass(frozen=True,slots=True)
class TrustRootTransition:
    schema: str
    kind: RootTransitionKind
    authority_id: str
    sequence: int
    previous_digest: str
    old_epoch: int
    new_epoch: int
    new_root_keys: tuple[tuple[str,str],...]
    new_root_threshold: int
    new_recovery_keys: tuple[tuple[str,str],...]
    new_recovery_threshold: int
    signatures: tuple[RootSignature,...]=()

def transition_payload(t:TrustRootTransition)->bytes:
    return _canonical({"schema":t.schema,"kind":t.kind.value,"authority_id":t.authority_id,
        "sequence":t.sequence,"previous_digest":t.previous_digest,"old_epoch":t.old_epoch,
        "new_epoch":t.new_epoch,"new_root_keys":[list(x) for x in t.new_root_keys],
        "new_root_threshold":t.new_root_threshold,"new_recovery_keys":[list(x) for x in t.new_recovery_keys],
        "new_recovery_threshold":t.new_recovery_threshold})

def transition_digest(t:TrustRootTransition)->str:
    return hashlib.sha256(transition_payload(t)).hexdigest()

def sign_root_transition(t:TrustRootTransition,signers:Mapping[str,Ed25519PrivateKey])->TrustRootTransition:
    payload=transition_payload(t)
    signatures=tuple(RootSignature(k,signers[k].sign(payload).hex()) for k in sorted(signers))
    return TrustRootTransition(t.schema,t.kind,t.authority_id,t.sequence,t.previous_digest,t.old_epoch,
        t.new_epoch,t.new_root_keys,t.new_root_threshold,t.new_recovery_keys,t.new_recovery_threshold,signatures)

@dataclass(frozen=True,slots=True)
class TrustRootHistory:
    genesis: TrustRootPolicy
    transitions: tuple[TrustRootTransition,...]=()

    @property
    def head_digest(self)->str:
        return transition_digest(self.transitions[-1]) if self.transitions else hashlib.sha256(_canonical({
            "authority_id":self.genesis.authority_id,"epoch":self.genesis.epoch,
            "root_keys":[list(x) for x in self.genesis.root_keys],"root_threshold":self.genesis.root_threshold,
            "recovery_keys":[list(x) for x in self.genesis.recovery_keys],
            "recovery_threshold":self.genesis.recovery_threshold})).hexdigest()

    @property
    def current_policy(self)->TrustRootPolicy:
        if not self.transitions: return self.genesis
        t=self.transitions[-1]
        return TrustRootPolicy(t.authority_id,t.new_epoch,t.new_root_keys,t.new_root_threshold,
                               t.new_recovery_keys,t.new_recovery_threshold)

class RootHistoryStatus(str,Enum):
    VALID="VALID"
    INVALID="INVALID"

class RootReconciliationStatus(str,Enum):
    SAME_HISTORY="SAME_HISTORY"
    LOCAL_IS_PREFIX="LOCAL_IS_PREFIX"
    REMOTE_IS_PREFIX="REMOTE_IS_PREFIX"
    FORK_CONFIRMED="FORK_CONFIRMED"
    INVALID_LOCAL_HISTORY="INVALID_LOCAL_HISTORY"
    INVALID_REMOTE_HISTORY="INVALID_REMOTE_HISTORY"
    DIFFERENT_AUTHORITY="DIFFERENT_AUTHORITY"
    DIFFERENT_GENESIS="DIFFERENT_GENESIS"

@dataclass(frozen=True,slots=True)
class RootHistoryValidation:
    status:RootHistoryStatus
    history:TrustRootHistory
    policies:tuple[TrustRootPolicy,...]
    transition_digests:tuple[str,...]
    issues:tuple[str,...]

@dataclass(frozen=True,slots=True)
class RootReconciliation:
    status:RootReconciliationStatus
    common_prefix_length:int
    first_conflicting_sequence:int|None
    local_conflict_digest:str|None
    remote_conflict_digest:str|None
    local_history:TrustRootHistory
    remote_history:TrustRootHistory
    winner_selected:bool=False

def _verify_transition(policy:TrustRootPolicy,t:TrustRootTransition,expected_sequence:int,previous:str)->bool:
    if (t.schema!="uiet.trust-root-transition.v1" or t.authority_id!=policy.authority_id
        or t.sequence!=expected_sequence or t.previous_digest!=previous
        or t.old_epoch!=policy.epoch or t.new_epoch!=policy.epoch+1):
        return False
    try:
        new_policy=TrustRootPolicy(t.authority_id,t.new_epoch,t.new_root_keys,t.new_root_threshold,
                                   t.new_recovery_keys,t.new_recovery_threshold)
    except (ValueError,TypeError):
        return False
    if new_policy.authority_id!=policy.authority_id: return False
    if t.kind is RootTransitionKind.ROTATION:
        allowed=dict(policy.root_keys); threshold=policy.root_threshold
    elif t.kind is RootTransitionKind.RECOVERY:
        allowed=dict(policy.recovery_keys); threshold=policy.recovery_threshold
    else: return False
    payload=transition_payload(t); valid=set(); seen=set()
    for sig in t.signatures:
        if sig.signer_id in seen: continue
        seen.add(sig.signer_id); public=allowed.get(sig.signer_id)
        if public is None or not _valid_signature(sig.signature_hex): continue
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(public)).verify(bytes.fromhex(sig.signature_hex),payload)
            valid.add(sig.signer_id)
        except (InvalidSignature,ValueError): pass
    return len(valid)>=threshold

def create_root_transition(history:TrustRootHistory,*,kind:RootTransitionKind,
    new_root_keys:tuple[tuple[str,str],...],new_root_threshold:int,
    new_recovery_keys:tuple[tuple[str,str],...],new_recovery_threshold:int,
    signers:Mapping[str,Ed25519PrivateKey])->TrustRootTransition:
    policy=history.current_policy
    unsigned=TrustRootTransition("uiet.trust-root-transition.v1",kind,policy.authority_id,
        len(history.transitions)+1,history.head_digest,policy.epoch,policy.epoch+1,
        tuple(sorted(new_root_keys)),new_root_threshold,tuple(sorted(new_recovery_keys)),
        new_recovery_threshold,())
    return sign_root_transition(unsigned,signers)

def append_root_transition(history:TrustRootHistory,t:TrustRootTransition)->TrustRootHistory:
    policy=history.current_policy
    if not _verify_transition(policy,t,len(history.transitions)+1,history.head_digest):
        raise ValueError("Trust-root transition failed chain, epoch, policy, or signer-threshold verification.")
    return TrustRootHistory(history.genesis,history.transitions+(t,))

def validate_root_history(history:TrustRootHistory)->RootHistoryValidation:
    try: policy=history.genesis
    except (ValueError,TypeError) as exc:
        return RootHistoryValidation(RootHistoryStatus.INVALID,history,(),(),(str(exc),))
    policies=[policy]; digests=[]; issues=[]; previous=hashlib.sha256(_canonical({
        "authority_id":policy.authority_id,"epoch":policy.epoch,"root_keys":[list(x) for x in policy.root_keys],
        "root_threshold":policy.root_threshold,"recovery_keys":[list(x) for x in policy.recovery_keys],
        "recovery_threshold":policy.recovery_threshold})).hexdigest()
    for index,t in enumerate(history.transitions,1):
        if not _verify_transition(policy,t,index,previous):
            issues.append(f"Invalid trust-root transition at sequence {index}.")
            break
        digest=transition_digest(t); digests.append(digest)
        policy=TrustRootPolicy(t.authority_id,t.new_epoch,t.new_root_keys,t.new_root_threshold,
                               t.new_recovery_keys,t.new_recovery_threshold)
        policies.append(policy); previous=digest
    return RootHistoryValidation(RootHistoryStatus.INVALID if issues else RootHistoryStatus.VALID,
        history,tuple(policies),tuple(digests),tuple(issues))

def reconcile_root_histories(local:TrustRootHistory,remote:TrustRootHistory)->RootReconciliation:
    if local.genesis.authority_id!=remote.genesis.authority_id:
        status=RootReconciliationStatus.DIFFERENT_AUTHORITY
    elif local.genesis!=remote.genesis:
        status=RootReconciliationStatus.DIFFERENT_GENESIS
    else:
        left=validate_root_history(local); right=validate_root_history(remote)
        if left.status is not RootHistoryStatus.VALID:
            return RootReconciliation(RootReconciliationStatus.INVALID_LOCAL_HISTORY,0,None,None,None,local,remote)
        if right.status is not RootHistoryStatus.VALID:
            return RootReconciliation(RootReconciliationStatus.INVALID_REMOTE_HISTORY,0,None,None,None,local,remote)
        common=0
        for a,b in zip(left.transition_digests,right.transition_digests):
            if a!=b: break
            common+=1
        if common<min(len(left.transition_digests),len(right.transition_digests)):
            return RootReconciliation(RootReconciliationStatus.FORK_CONFIRMED,common,common+1,
                left.transition_digests[common],right.transition_digests[common],local,remote)
        if len(left.transition_digests)==len(right.transition_digests): status=RootReconciliationStatus.SAME_HISTORY
        elif len(left.transition_digests)<len(right.transition_digests): status=RootReconciliationStatus.LOCAL_IS_PREFIX
        else: status=RootReconciliationStatus.REMOTE_IS_PREFIX
        return RootReconciliation(status,common,None,None,None,local,remote)
    return RootReconciliation(status,0,None,None,None,local,remote)
