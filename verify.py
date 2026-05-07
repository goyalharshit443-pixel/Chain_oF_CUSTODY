import argparse
import os
from blockchain import Blockchain


def cmd_init(args):
    bc = Blockchain()
    print("Initialized data directory and genesis block at:", bc.chain_file)


def cmd_add(args):
    bc = Blockchain()
    if not os.path.exists(args.file):
        print("File not found:", args.file)
        return
    metadata = {
        "case_id": args.case,
        "officer": args.officer,
        "description": args.desc,
        "original_filename": os.path.basename(args.file),
    }
    block, stored_path = bc.add_evidence(args.file, metadata)
    print("Evidence added as block index", block["index"])
    print("Stored file:", stored_path)
    print("Block hash:", block["hash"])


def cmd_verify(args):
    bc = Blockchain()
    ok, msg = bc.verify_chain()
    print(msg)


def cmd_list(args):
    bc = Blockchain()
    for b in bc.get_chain():
        print(f"[{b['index']}] {b['timestamp']} case={b.get('metadata',{}).get('case_id','-')} hash={b['hash']}")


def cmd_get(args):
    bc = Blockchain()
    b = bc.get_block(args.index)
    if not b:
        print("No block at that index")
        return
    # try to find file in evidence dir by prefix
    prefix = b["evidence_hash"]
    for name in os.listdir(bc.evidence_dir):
        if name.startswith(prefix):
            print("Stored file path:", os.path.join(bc.evidence_dir, name))
            return
    print("Evidence file not found locally")


def main():
    p = argparse.ArgumentParser(description="Simple blockchain evidence CLI")
    sub = p.add_subparsers(dest="cmd")

    sub_init = sub.add_parser("init")
    sub_init.set_defaults(func=cmd_init)

    sub_add = sub.add_parser("add")
    sub_add.add_argument("--file", required=True)
    sub_add.add_argument("--case", required=True)
    sub_add.add_argument("--officer", required=True)
    sub_add.add_argument("--desc", default="")
    sub_add.set_defaults(func=cmd_add)

    sub_verify = sub.add_parser("verify")
    sub_verify.set_defaults(func=cmd_verify)

    sub_list = sub.add_parser("list")
    sub_list.set_defaults(func=cmd_list)

    sub_get = sub.add_parser("get")
    sub_get.add_argument("index", type=int)
    sub_get.set_defaults(func=cmd_get)

    args = p.parse_args()
    if not hasattr(args, "func"):
        p.print_help()
        return
    args.func(args)


if __name__ == "__main__":
    main()
