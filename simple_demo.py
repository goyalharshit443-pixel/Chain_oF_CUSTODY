"""
SIMPLE HASH CHANGE DEMONSTRATION
=================================

Perfect for students - shows how hash changes with file modification
Run this: python simple_demo.py
"""

import hashlib
import os


def demo_hash_changes():
    """Show how modifying text changes hash dramatically"""
    
    print("\n" + "="*80)
    print("HASH CHANGE DEMONSTRATION".center(80))
    print("Shows why tampering is detectable".center(80))
    print("="*80 + "\n")
    
    # Example 1: Crime scene evidence
    print("EXAMPLE 1: Crime Scene Evidence")
    print("-" * 80 + "\n")
    
    evidence1 = "Crime scene weapon FOUND at location Building A"
    evidence2 = "Crime scene weapon NOT FOUND at location Building A"
    
    hash1 = hashlib.sha256(evidence1.encode()).hexdigest()
    hash2 = hashlib.sha256(evidence2.encode()).hexdigest()
    
    print(f"Original:  {evidence1}")
    print(f"Hash 1:    {hash1}\n")
    
    print(f"Modified:  {evidence2}")  
    print(f"Hash 2:    {hash2}\n")
    
    print(f"Changed: 'FOUND' → 'NOT FOUND' (added 4 characters)\n")
    
    print("Compare hashes:")
    print(f"  {hash1[:40]}...")
    print(f"  {hash2[:40]}...")
    print(f"\nResult: ✗ COMPLETELY DIFFERENT\n")
    
    # Example 2: One pixel change
    print("\n" + "="*80)
    print("EXAMPLE 2: One Character Change")
    print("-" * 80 + "\n")
    
    photo1 = "photo_of_crime_scene_december_15_2024.jpg"
    photo2 = "photo_of_crime_scene_december_16_2024.jpg"
    
    hash_p1 = hashlib.sha256(photo1.encode()).hexdigest()
    hash_p2 = hashlib.sha256(photo2.encode()).hexdigest()
    
    print(f"Original:  {photo1}")
    print(f"Hash 1:    {hash_p1}\n")
    
    print(f"Modified:  {photo2}")  
    print(f"Hash 2:    {hash_p2}\n")
    
    # Find what changed
    print("What changed:")
    for i, (c1, c2) in enumerate(zip(photo1, photo2)):
        if c1 != c2:
            print(f"  Position {i}: '{c1}' → '{c2}'")
    
    print("\nChange: 1 character ('15' → '16')\n")
    print("Hash comparison:")
    print(f"  {hash_p1[:40]}...")
    print(f"  {hash_p2[:40]}...")
    
    # Count differences
    diffs = sum(1 for c1, c2 in zip(hash_p1, hash_p2) if c1 != c2)
    print(f"\nDifferent characters in hash: {diffs}/64\n")
    print("Result: ✗ ALMOST EVERY CHARACTER CHANGED\n")
    
    # Example 3: Identical files
    print("\n" + "="*80)
    print("EXAMPLE 3: Same Content = Same Hash")
    print("-" * 80 + "\n")
    
    evidence_a = "Evidence from case 2024-001"
    evidence_b = "Evidence from case 2024-001"
    
    hash_a = hashlib.sha256(evidence_a.encode()).hexdigest()
    hash_b = hashlib.sha256(evidence_b.encode()).hexdigest()
    
    print(f"Evidence A: {evidence_a}")
    print(f"Hash A:     {hash_a}\n")
    
    print(f"Evidence B: {evidence_b}")
    print(f"Hash B:     {hash_b}\n")
    
    if hash_a == hash_b:
        print("Result: ✓ HASHES ARE IDENTICAL\n")
        print("Key insight: Same content always produces same hash!")
        print("(This is how we prove authenticity)\n")
    
    # Example 4: Show blockchain linking
    print("\n" + "="*80)
    print("EXAMPLE 4: How Blockchain Uses Hashes")
    print("-" * 80 + "\n")
    
    print("Creating a simple blockchain:\n")
    
    # Block 0
    block0_data = "GENESIS"
    block0_hash = hashlib.sha256(block0_data.encode()).hexdigest()
    
    print(f"Block 0: Data='{block0_data}'")
    print(f"         Hash={block0_hash[:20]}...\n")
    
    # Block 1 links to Block 0
    block1_data = f"Evidence1|PrevHash:{block0_hash}"
    block1_hash = hashlib.sha256(block1_data.encode()).hexdigest()
    
    print(f"Block 1: Data='Evidence1'")
    print(f"         PrevHash={block0_hash[:20]}...")
    print(f"         Hash={block1_hash[:20]}...\n")
    
    # Block 2 links to Block 1
    block2_data = f"Evidence2|PrevHash:{block1_hash}"
    block2_hash = hashlib.sha256(block2_data.encode()).hexdigest()
    
    print(f"Block 2: Data='Evidence2'")
    print(f"         PrevHash={block1_hash[:20]}...")
    print(f"         Hash={block2_hash[:20]}...\n")
    
    # Show tampering
    print("\n" + "-"*40)
    print("⚠️  ATTACKER MODIFIES BLOCK 1\n")
    
    tampered_block1_data = f"HACKED|PrevHash:{block0_hash}"
    tampered_block1_hash = hashlib.sha256(tampered_block1_data.encode()).hexdigest()
    
    print(f"Block 1: Data='HACKED'")
    print(f"         OldHash={block1_hash[:20]}...")
    print(f"         NewHash={tampered_block1_hash[:20]}...\n")
    
    print(f"Block 2: PrevHash should be {block1_hash[:20]}...")
    print(f"         But Block 1 now has {tampered_block1_hash[:20]}...")
    print(f"         → MISMATCH! TAMPERING DETECTED!\n")
    
    # Conclusion
    print("\n" + "="*80)
    print("KEY TAKEAWAYS")
    print("="*80 + "\n")
    
    print("""
1. AVALANCHE EFFECT
   - Tiny change in input = huge change in hash
   - This is by design (SHA-256 property)
   - Makes tampering obvious

2. DETERMINISTIC
   - Same input always gives same hash
   - Different input always gives different hash
   - No exceptions - it's math!

3. ONE-WAY FUNCTION
   - Cannot reverse: hash → original
   - Can only go forward: file → hash
   - Like burning a bridge

4. BLOCKCHAIN APPLICATION
   - Each block contains previous block's hash
   - Creating a link: Block2 → Block1 → Block0
   - Modify Block1 → Block2's Link Breaks
   - Tampering creates an obvious break in chain

5. FORENSIC EVIDENCE USE
   - Officer uploads evidence: Hash = abc123...
   - 2 years later: Re-hash evidence
   - If hash = abc123... → Original, admissible!
   - If hash ≠ abc123... → Tampered, inadmissible!

BOTTOM LINE: Hash changes prove tampering instantly!
    """)
    
    print("="*80 + "\n")
    
    # Interactive part
    print("\nWANT TO TRY IT YOURSELF?\n")
    
    try_it = input("Enter text for file 1 (or press Enter for example): ").strip()
    if not try_it:
        try_it = "Original evidence"
    
    try_it_hash = hashlib.sha256(try_it.encode()).hexdigest()
    
    print(f"\nYour text:  {try_it}")
    print(f"Hash:       {try_it_hash}\n")
    
    try_modify = input("Now modify it slightly (or press Enter to skip): ").strip()
    
    if try_modify:
        try_modify_hash = hashlib.sha256(try_modify.encode()).hexdigest()
        
        print(f"\nModified:   {try_modify}")
        print(f"Hash:       {try_modify_hash}\n")
        
        if try_it_hash == try_modify_hash:
            print("✓ Hashes match (you didn't actually modify it!)\n")
        else:
            print("✗ Hashes do NOT match (modification detected!)\n")
            
            # Count changes
            diffs = sum(1 for c1, c2 in zip(try_it_hash, try_modify_hash) if c1 != c2)
            print(f"Different hash characters: {diffs}/64")
            print(f"That's even though you only changed: {sum(1 for c1, c2 in zip(try_it, try_modify) if c1 != c2)} characters\n")
            
            print("THIS IS THE AVALANCHE EFFECT!")
            print("Small input change = Large hash change\n")
    
    print("\n" + "="*80)
    print("Demo complete! Now understand why blockchain matters for forensics!")
    print("="*80 + "\n")


if __name__ == "__main__":
    demo_hash_changes()
    
    input("\nPress Enter to exit...\n")
