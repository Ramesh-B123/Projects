import json

EXT = "\x1e"

def make_invocation(target, invocation_id, args):
    return json.dumps({
        "type": 1,
        "target": target,
        "invocationId": str(invocation_id),
        "arguments": args
    }) + EXT
