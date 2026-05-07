"""
BLOCKCHAIN EVIDENCE TAMPERING DEMONSTRATION
=============================================

This tool demonstrates how tampering with evidence changes its hash,
proving the importance of blockchain verification in forensics.

Educational tool for cybersecurity students.
"""

import hashlib
import os
import shutil
from pathlib import Path
from datetime import datetime


class TamperingDemo:
    def __init__(self):
        self.demo_dir = "demo_tampering"
        self.original_file = None
        self.original_hash = None
        self.tampered_file = None
        self.tampered_hash = None
        os.makedirs(self.demo_dir, exist_ok=True)
    
    def compute_hash(self, file_path):
        """Compute SHA-256 hash of a file"""
        hash_obj = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_obj.update(chunk)
        return hash_obj.hexdigest()
    
    def print_header(self):
        print("\n" + "="*80)
        print("BLOCKCHAIN EVIDENCE TAMPERING DEMONSTRATION".center(80))
        print("="*80 + "\n")
    
    def print_section(self, title):
        print(f"\n{'─'*80}")
        print(f"  {title}")
        print(f"{'─'*80}\n")
    
    def demo_1_simple_text(self):
        """Demo 1: Show hash changes with simple text file tampering"""
        self.print_section("DEMO 1: TEXT FILE TAMPERING")
        
        # Create original evidence file
        original_path = os.path.join(self.demo_dir, "evidence_1_original.txt")
        with open(original_path, 'w') as f:
            f.write("ORIGINAL EVIDENCE: Murder weapon found at crime scene, Location: Building A")
        
        original_hash = self.compute_hash(original_path)
        
        print("📄 ORIGINAL EVIDENCE FILE:")
        print(f"   Filename: evidence_1_original.txt")
        with open(original_path, 'r') as f:
            content = f.read()
        print(f"   Content:  {content}")
        print(f"\n   Hash:     {original_hash}")
        print(f"   Length:   {len(content)} bytes")
        
        # Create tampered version
        tampered_path = os.path.join(self.demo_dir, "evidence_1_tampered.txt")
        with open(tampered_path, 'w') as f:
            f.write("ORIGINAL EVIDENCE: Murder weapon NOT found at crime scene, Location: Building B")
        
        tampered_hash = self.compute_hash(tampered_path)
        
        print("\n" + "="*80)
        print("⚠️  TAMPERING DETECTED: Evidence file modified!")
        print("="*80 + "\n")
        
        print("📄 TAMPERED EVIDENCE FILE:")
        print(f"   Filename: evidence_1_tampered.txt")
        with open(tampered_path, 'r') as f:
            content_tampered = f.read()
        print(f"   Content:  {content_tampered}")
        print(f"\n   Hash:     {tampered_hash}")
        print(f"   Length:   {len(content_tampered)} bytes")
        
        # Show comparison
        print("\n" + "="*80)
        print("HASH COMPARISON (Proof of Tampering):")
        print("="*80)
        print(f"\n   Original Hash: {original_hash}")
        print(f"   Tampered Hash: {tampered_hash}")
        
        # Show character-by-character differences in hashes
        print(f"\n   Differences (first 10 characters):")
        print(f"   Original: {original_hash[:10]}...")
        print(f"   Tampered: {tampered_hash[:10]}...")
        
        if original_hash == tampered_hash:
            print(f"\n   ✓ HASHES MATCH (File is authentic)")
        else:
            print(f"\n   ✗ HASHES DO NOT MATCH (File has been tampered!)")
        
        # Show what changed
        print(f"\n   Text changes:")
        print(f"   Original: 'found'        → Tampered: 'NOT found'")
        print(f"   Original: 'Building A'   → Tampered: 'Building B'")
        print(f"\n   Result: Hash completely changed! ↓")
        print(f"   Original: {original_hash[:20]}...")
        print(f"   Tampered: {tampered_hash[:20]}...")
    
    def demo_2_image_modification(self):
        """Demo 2: Show binary file tampering changes hash"""
        self.print_section("DEMO 2: BINARY FILE TAMPERING (Image Simulation)")
        
        # Create a binary file simulating an image
        original_path = os.path.join(self.demo_dir, "evidence_2_original.bin")
        
        # Create binary data (simulating image)
        binary_data = bytes([
            0xFF, 0xD8, 0xFF, 0xE0,  # JPEG header
            0x00, 0x10, 0x4A, 0x46,
            0x49, 0x46, 0x00, 0x01,
            # Simulated image data
            *[i % 256 for i in range(1000)]  # Random pixel data
        ])
        
        with open(original_path, 'wb') as f:
            f.write(binary_data)
        
        original_hash = self.compute_hash(original_path)
        
        print("🖼️  ORIGINAL IMAGE FILE:")
        print(f"   Filename: evidence_2_original.bin")
        print(f"   Size:     {os.path.getsize(original_path)} bytes")
        print(f"   Type:     Binary image file")
        print(f"   Hash:     {original_hash}")
        
        # Create tampered version (modify just 1 byte)
        tampered_path = os.path.join(self.demo_dir, "evidence_2_tampered.bin")
        tampered_data = bytearray(binary_data)
        tampered_data[100] = (tampered_data[100] + 1) % 256  # Change 1 byte
        
        with open(tampered_path, 'wb') as f:
            f.write(tampered_data)
        
        tampered_hash = self.compute_hash(tampered_path)
        
        print("\n" + "="*80)
        print("⚠️  TAMPERING DETECTED: Image file modified (1 byte changed)!")
        print("="*80 + "\n")
        
        print("🖼️  TAMPERED IMAGE FILE:")
        print(f"   Filename: evidence_2_tampered.bin")
        print(f"   Size:     {os.path.getsize(tampered_path)} bytes (SAME SIZE!)")
        print(f"   Type:     Binary image file")
        print(f"   Hash:     {tampered_hash}")
        
        # Show comparison
        print("\n" + "="*80)
        print("HASH COMPARISON (Tampering Proof):")
        print("="*80)
        print(f"\n   Original Hash: {original_hash}")
        print(f"   Tampered Hash: {tampered_hash}")
        
        print(f"\n   KEY INSIGHT: Only 1 byte changed out of {os.path.getsize(original_path)} bytes")
        print(f"   Original: Byte #100 = {binary_data[100]}")
        print(f"   Tampered: Byte #100 = {tampered_data[100]}")
        print(f"\n   Yet the entire hash changed completely! (Avalanche Effect)")
        print(f"   Original: {original_hash[:30]}...")
        print(f"   Tampered: {tampered_hash[:30]}...")
        
        if original_hash == tampered_hash:
            print(f"\n   ✓ HASHES MATCH (File is authentic)")
        else:
            print(f"\n   ✗ HASHES DO NOT MATCH (File has been tampered!)")
    
    def demo_3_blockchain_verification(self):
        """Demo 3: Show how blockchain detects tampering"""
        self.print_section("DEMO 3: BLOCKCHAIN TAMPERING DETECTION")
        
        print("Simulating blockchain with 3 blocks:\n")
        
        # Block 0 (Genesis)
        block_0_data = "GENESIS BLOCK - Chain Started"
        block_0_hash = hashlib.sha256(block_0_data.encode()).hexdigest()
        
        print("Block 0 (Genesis):")
        print(f"  Data: {block_0_data}")
        print(f"  Hash: {block_0_hash}")
        
        # Block 1
        block_1_data = "Evidence A uploaded by Officer Jane"
        block_1_prev_hash = block_0_hash
        block_1_full = f"{block_1_data}|{block_1_prev_hash}"
        block_1_hash = hashlib.sha256(block_1_full.encode()).hexdigest()
        
        print(f"\nBlock 1:")
        print(f"  Data: {block_1_data}")
        print(f"  Prev Hash: {block_1_prev_hash}")
        print(f"  Hash: {block_1_hash}")
        
        # Block 2
        block_2_data = "Evidence B uploaded by Officer Smith"
        block_2_prev_hash = block_1_hash
        block_2_full = f"{block_2_data}|{block_2_prev_hash}"
        block_2_hash = hashlib.sha256(block_2_full.encode()).hexdigest()
        
        print(f"\nBlock 2:")
        print(f"  Data: {block_2_data}")
        print(f"  Prev Hash: {block_2_prev_hash}")
        print(f"  Hash: {block_2_hash}")
        
        print("\n" + "="*80)
        print("CHAIN VERIFICATION: OK ✓")
        print("="*80)
        
        print("\n" + "="*80)
        print("⚠️  ATTACKER MODIFIES BLOCK 1")
        print("="*80 + "\n")
        
        # Tampered block 1
        block_1_tampered = "Evidence A uploaded by Officer HACKER"
        block_1_tampered_full = f"{block_1_tampered}|{block_1_prev_hash}"
        block_1_tampered_hash = hashlib.sha256(block_1_tampered_full.encode()).hexdigest()
        
        print("Block 1 (Modified):")
        print(f"  Data: {block_1_tampered}")
        print(f"  OLD Hash: {block_1_hash}")
        print(f"  NEW Hash: {block_1_tampered_hash}")
        
        print("\n" + "="*80)
        print("CHAIN VERIFICATION RESULT:")
        print("="*80 + "\n")
        
        print("Checking Block 2:")
        print(f"  Block 2.prev_hash:    {block_2_prev_hash}")
        print(f"  Block 1.current_hash: {block_1_tampered_hash}")
        print(f"\n  Do they match? {block_2_prev_hash == block_1_tampered_hash}")
        
        if block_2_prev_hash != block_1_tampered_hash:
            print(f"\n  ✗ MISMATCH DETECTED!")
            print(f"    Block 2 points to OLD Block 1 hash: {block_2_prev_hash[:20]}...")
            print(f"    But Block 1 now has NEW hash:      {block_1_tampered_hash[:20]}...")
            print(f"\n  TAMPERING PROVEN! Chain is broken at Block 2")
        
        print("\n" + "="*80)
        print("KEY INSIGHT:")
        print("="*80)
        print("\nAttacker cannot just change Block 1's data and hash.")
        print("Block 2 already contains the OLD hash as reference.")
        print("To hide tampering, attacker would need to modify Block 2 too.")
        print("Which would break Block 3's reference.")
        print("And so on... creating an OBVIOUS trail of tampering!\n")
    
    def demo_4_real_files(self):
        """Demo 4: Work with real files from the project"""
        self.print_section("DEMO 4: REAL EVIDENCE FILES (From Project)")
        
        evidence_dir = "data/evidence_files"
        if not os.path.exists(evidence_dir):
            print(f"❌ Evidence directory not found: {evidence_dir}")
            print("   Please run this after uploading evidence to the project.\n")
            return
        
        files = list(Path(evidence_dir).glob("*"))
        if not files:
            print(f"❌ No evidence files found in: {evidence_dir}")
            print("   Please upload evidence first.\n")
            return
        
        print(f"Found {len(files)} evidence file(s) in project:\n")
        
        for i, file_path in enumerate(files[:3], 1):  # Show first 3 files
            file_hash = self.compute_hash(str(file_path))
            file_size = os.path.getsize(file_path)
            
            print(f"{i}. File: {file_path.name}")
            print(f"   Size: {file_size} bytes")
            print(f"   Hash: {file_hash}\n")
        
        # If we have at least one file, create a tampered copy for demo
        if files:
            original_file = files[0]
            demo_file = os.path.join(self.demo_dir, "evidence_demo_original.tmp")
            demo_tampered = os.path.join(self.demo_dir, "evidence_demo_tampered.tmp")
            
            print("="*80)
            print("CREATING DEMO: Tampering with a real evidence file")
            print("="*80 + "\n")
            
            # Copy original
            shutil.copy(str(original_file), demo_file)
            original_hash = self.compute_hash(demo_file)
            
            print(f"Original file: {os.path.basename(original_file)}")
            print(f"Original hash: {original_hash}")
            
            # Create tampered version
            shutil.copy(demo_file, demo_tampered)
            with open(demo_tampered, 'r+b') as f:
                f.seek(10)
                current_byte = f.read(1)
                f.seek(10)
                f.write(bytes([(current_byte[0] + 1) % 256]))
            
            tampered_hash = self.compute_hash(demo_tampered)
            
            print(f"\nTampered file: evidence_demo_tampered.tmp")
            print(f"Tampered hash: {tampered_hash}")
            
            print(f"\n✗ Tampering detected: Hashes do not match")
            print(f"  Original: {original_hash}")
            print(f"  Tampered: {tampered_hash}\n")
    
    def print_conclusion(self):
        """Print conclusion and key takeaways"""
        self.print_section("CONCLUSION: Why This Matters for Evidence")
        
        print("""
In forensic evidence management, hashing provides CRYPTOGRAPHIC PROOF that
evidence hasn't been modified.

KEY TAKEAWAYS:

1. ONE CHANGE = COMPLETE HASH CHANGE (Avalanche Effect)
   - Adding 1 character to text completely changes the hash
   - Modifying 1 bit in binary completely changes the hash
   - This is by design (SHA-256 property)

2. HASH COLLISION IS IMPOSSIBLE (Practically)
   - You cannot find two different files with the same hash
   - Probability: 1 in 2^256 (more atoms in universe!)
   - This ensures uniqueness and authenticity

3. BLOCKCHAIN USES HASHING FOR CHAIN INTEGRITY
   - Each block contains previous block's hash
   - If block 1 is modified, its hash changes
   - Block 2's reference (prev_hash) no longer matches
   - Tampering is IMMEDIATELY DETECTABLE

4. IN COURT
   - Officer uploads evidence: Hash = abc123...
   - 2 years later at trial: Re-hash evidence
   - If hash still = abc123... → EVIDENCE IS AUTHENTIC
   - If hash changed → EVIDENCE IS TAMPERED (inadmissible!)

5. BLOCKCHAIN ≠ UNHACKABLE
   - Blockchain can be modified (technically)
   - But modifications are DETECTABLE
   - This is detective control (catches attacker)
   - Not preventive control (prevents attacker)

DEMONSTRATION CONCLUSION:

The evidence for your case must pass this test:
  ✓ Original hash (from day of upload)
  ✓ Current hash (computed today)
  
  If SAME → Evidence is authentic and admissible ✓
  If DIFFERENT → Evidence was tampered and is inadmissible ✗

This is why blockchain matters in 21st century law enforcement.
        """)
    
    def run_all_demos(self):
        """Run all demonstrations"""
        self.print_header()
        
        try:
            self.demo_1_simple_text()
            input("\n\nPress Enter to continue to Demo 2...")
            
            self.demo_2_image_modification()
            input("\n\nPress Enter to continue to Demo 3...")
            
            self.demo_3_blockchain_verification()
            input("\n\nPress Enter to continue to Demo 4...")
            
            self.demo_4_real_files()
            input("\n\nPress Enter to see Conclusion...")
            
            self.print_conclusion()
            
            print("\n" + "="*80)
            print(f"Demo files saved in: {self.demo_dir}/")
            print("="*80 + "\n")
            
        except KeyboardInterrupt:
            print("\n\n❌ Demo interrupted by user\n")


if __name__ == "__main__":
    demo = TamperingDemo()
    
    print("\nBLOCKCHAIN EVIDENCE TAMPERING DEMONSTRATION")
    print("=========================================\n")
    print("Select demonstration type:\n")
    print("1. Run all demos (recommended for learning)")
    print("2. Demo 1: Text file tampering")
    print("3. Demo 2: Binary file tampering")
    print("4. Demo 3: Blockchain tampering detection")
    print("5. Demo 4: Real evidence files from project")
    print("6. Exit\n")
    
    choice = input("Enter choice (1-6): ").strip()
    
    if choice == "1":
        demo.run_all_demos()
    elif choice == "2":
        demo.print_header()
        demo.demo_1_simple_text()
    elif choice == "3":
        demo.print_header()
        demo.demo_2_image_modification()
    elif choice == "4":
        demo.print_header()
        demo.demo_3_blockchain_verification()
    elif choice == "5":
        demo.print_header()
        demo.demo_4_real_files()
    elif choice == "6":
        print("Exiting...\n")
    else:
        print("Invalid choice\n")
