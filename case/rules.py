"""Three teaching examples. The second receives resolved facts for illustration.
In the actual C2 run the model inferred identities and applied the rule as an instruction.
"""
from hashlib import sha256
from json import dumps

def schedule(start, stop, stride, capacity):
    """One continuous span, end exclusive. Restart at a clock gap."""
    if stride <= 0 or capacity <= 0:
        raise ValueError("stride and capacity must be positive")
    for k, frame in enumerate(range(start, stop, stride)):
        yield frame, 1 + k // capacity

def changes(previous, current):
    if previous is None or current is None:
        return None  # unresolved view
    return current - previous, previous - current

def observer(infer, validate):
    """One store per node run. Disable eligibility for independent responses or repairs."""
    valid = {}
    def observe(settings, messages, pictures, *, eligible=True):
        manifest = [[label, kind, sha256(data).hexdigest()] for label, kind, data in pictures]
        payload = dumps([settings, messages, manifest], ensure_ascii=False, allow_nan=False)
        key = sha256(payload.encode()).digest()
        if eligible and key in valid:
            return validate(valid[key])
        answer = infer(settings, messages, pictures)
        result = validate(answer)
        if eligible and result["complete"] and len(valid) < 32:
            valid[key] = answer
        return result
    return observe

if __name__ == "__main__":
    sample = list(schedule(0, 2195, 10, 29))
    assert len(sample) == 220 and sample[-1] == (2190, 8)
    assert sample[28:30] == [(280, 1), (290, 2)]
    assert sample[81:83] == [(810, 3), (820, 3)]
    a = {("lobster","held by","vendor and man"), ("lobster","color","red")}
    b = {("lobster","held by","man alone, moving right"), ("lobster","color","red")}
    assert changes(a,b) == ({("lobster","held by","man alone, moving right")},{("lobster","held by","vendor and man")})
    assert changes(b,None) is None
    calls = []
    def infer(*args):
        calls.append(1)
        return "ok"
    observe = observer(infer, lambda raw: {"complete": raw == "ok"})
    image = [("picture","image/jpeg",b"example")]
    for question in ["Who holds the lobster?", "Who holds the lobster?", "What color is the lobster?"]:
        observe({"model":"example"},[question],image)
    assert len(calls)==2
    print("8 batches, 220 pictures. Frames 810 and 820 in batch 3. The red color is unchanged. 2 calls for 3 requests.")
