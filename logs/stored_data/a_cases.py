import json
from datetime import datetime,timedelta,timezone
NOW=datetime.now(timezone.utc).replace(minute=0,second=0,microsecond=0)
def T(h,naive=False):
    d=NOW+timedelta(hours=h)
    return (d.replace(tzinfo=None) if naive else d).isoformat()
E=T(10)
S=lambda a=T(2),b=T(3):{"start":a,"end":b}
BASE={"space_slots":[S()],"dhw_slots":[],"expires_at":E,"created_at":T(-1)}
def P(**kw):
    d=dict(BASE,**kw); return d
def drop(k):
    d=dict(BASE); del d[k]; return d
CASES={
 "null_valid":BASE,
 "valid_auto":P(space_slots=None,dhw_slots=None),
 "root_list":[1,2],
 "root_str":"abc",
 "expiry_int":P(expires_at=5),
 "expiry_garbage":P(expires_at="soon"),
 "expiry_missing":drop("expires_at"),
 "slots_dict":P(space_slots={"a":1}),
 "slots_int":P(space_slots=7),
 "slot_not_obj":P(space_slots=["x"]),
 "slot_no_end":P(space_slots=[{"start":S()["start"]}]),
 "start_int":P(space_slots=[{"start":5,"end":S()["end"]}]),
 "start_garbage":P(space_slots=[S("nope")]),
 "start_NaN_token":'{"space_slots":[{"start":NaN,"end":"%s"}],"dhw_slots":[],"expires_at":"%s"}'%(T(3),E),
 "start_NaN_str":P(space_slots=[S("NaN")]),
 "end_before_start":P(space_slots=[S(T(4))]),
 "overlap":P(space_slots=[S(),S(T(2.5),T(4))]),
 "naive_slots_aware_exp":P(space_slots=[S(T(2,True),T(3,True))]),
 "naive_exp_aware_slots":P(expires_at=T(10,True)),
 "mixed_in_slot":P(space_slots=[S(T(2,True))]),
 "all_naive":P(expires_at=T(10,True),space_slots=[S(T(2,True),T(3,True))]),
 "created_int":P(created_at=5),
 "extra_key":P(zzz=1),
 "space_key_missing":drop("space_slots"),
 "expired":P(expires_at="2001-01-01T00:00:00+00:00",space_slots=[]),
}
