"""
QUICK HASH COMPARISON TOOL
===========================

Interactive tool to demonstrate how file tampering changes hashes.
Perfect for in-class demonstrations.
"""

import hashlib
import os
import sys
from pathlib import Path


def compute_file_hash(file_path):
    """Compute SHA-256 hash of a file"""
    hash_obj = hashlib.sha256()
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_obj.update(chunk)
        return hash_obj.hexdigest()
    except Exception as e:
        return f"Error: {e}"


def print_header():
    """Print fancy header"""
    print("\n" + "="*80)
    print("BLOCKCHAIN HASH VERIFICATION TOOL".center(80))
    print("Demonstrate file tampering detection".center(80))
    print("="*80 + "\n")


def print_hash_comparison(original_hash, tampered_hash):
    """Print visual hash comparison"""
    print("\n" + "─"*80)
    print("HASH COMPARISON (Visual Proof of Tampering)")
    print("─"*80 + "\n")
    
    print(f"Original Hash:  {original_hash}")
    print(f"Tampered Hash:  {tampered_hash}\n")
    
    # Show first 20 characters comparison
    print("First 20 characters comparison:")
    orig_first = original_hash[:20]
    temp_first = tampered_hash[:20]
    
    print(f"Original: {orig_first}...")
    print(f"Tampered: {temp_first}...\n")
    
    # Character-by-character comparison
    print("Character-by-character comparison:")
    matches = 0
    for i, (c1, c2) in enumerate(zip(original_hash[:20], tampered_hash[:20])):
        if c1 == c2:
            print(f"  Position {i+1}: {c1} = {c2}  ✓", end="")
            matches += 1
        else:
            print(f"  Position {i+1}: {c1} ≠ {c2}  ✗", end="")
        if (i + 1) % 2 == 0:
            print()
        else:
            print(" | ", end="")
    
    print(f"\n\nMatching characters: {matches}/20")
    print(f"Different characters: {20-matches}/20\n")
    
    if original_hash == tampered_hash:
        print("✓ HASHES MATCH - File is authentic (not modified)")
    else:
        print("✗ HASHES DO NOT MATCH - File has been tampered!")
    
    print("\n" + "="*80)


def mode_1_compare_two_files():
    """Mode 1: Compare two existing files"""
    print("\n" + "─"*80)
    print("MODE 1: Compare Two Files")
    print("─"*80 + "\n")
    
    file1 = input("Enter path to first file (original): ").strip()
    if not os.path.exists(file1):
        print(f"❌ File not found: {file1}\n")
        return
    
    file2 = input("Enter path to second file (tampered): ").strip()
    if not os.path.exists(file2):
        print(f"❌ File not found: {file2}\n")
        return
    
    print("\nComputing hashes...\n")
    
    hash1 = compute_file_hash(file1)
    hash2 = compute_file_hash(file2)
    
    size1 = os.path.getsize(file1)
    size2 = os.path.getsize(file2)
    
    print("FILE 1 (Original):")
    print(f"  Name: {os.path.basename(file1)}")
    print(f"  Size: {size1} bytes")
    print(f"  Hash: {hash1}\n")
    
    print("FILE 2 (Potentially Tampered):")
    print(f"  Name: {os.path.basename(file2)}")
    print(f"  Size: {size2} bytes")
    print(f"  Hash: {hash2}\n")
    
    print_hash_comparison(hash1, hash2)


def mode_2_create_demo_files():
    """Mode 2: Create demo files with text tampering"""
    print("\n" + "─"*80)
    print("MODE 2: Create & Tamper Demo Files")
    print("─"*80 + "\n")
    
    # Create demo directory
    demo_dir = "hash_demo"
    os.makedirs(demo_dir, exist_ok=True)
    
    # Get text from user
    print("Enter evidence description for demo:\n")
    original_text = input("  → ").strip()
    
    if not original_text:
        original_text = "EVIDENCE: Crime scene photograph from January 15, 2024, Location: Building A"
    
    # Create original file
    original_path = os.path.join(demo_dir, "01_ORIGINAL_EVIDENCE.txt")
    with open(original_path, 'w') as f:
        f.write(original_text)
    
    original_hash = compute_file_hash(original_path)
    
    print("\n" + "="*80)
    print("ORIGINAL EVIDENCE FILE CREATED")
    print("="*80 + "\n")
    
    print(f"Filename: {os.path.basename(original_path)}")
    print(f"Content:  {original_text}")
    print(f"Path:     {original_path}")
    print(f"Hash:     {original_hash}\n")
    
    # Ask for tampering
    print("─"*80)
    print("Now let's tamper with the evidence...\n")
    
    tampering_options = [
        "Change a word (e.g., 'found' → 'NOT found')",
        "Add a phrase",
        "Modify a date",
        "Custom tampering"
    ]
    
    print("Select tampering type:\n")
    for i, opt in enumerate(tampering_options, 1):
        print(f"{i}. {opt}")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    tampered_text = original_text
    
    if choice == "1":
        print("\nExample tamper words:")
        print("  'found' → 'NOT found'")
        print("  'Building A' → 'Building B'")
        print("  'January' → 'February'\n")
        word_to_replace = input("Enter word/phrase to replace: ").strip()
        replacement = input("Enter replacement: ").strip()
        tampered_text = original_text.replace(word_to_replace, replacement)
    
    elif choice == "2":
        phrase = input("Enter phrase to add: ").strip()
        tampered_text = original_text + " " + phrase
    
    elif choice == "3":
        date_to_replace = input("Enter date to change: ").strip()
        new_date = input("Enter new date: ").strip()
        tampered_text = original_text.replace(date_to_replace, new_date)
    
    elif choice == "4":
        tampered_text = input("Enter tampered text: ").strip()
    
    # Save tampered file
    tampered_path = os.path.join(demo_dir, "02_TAMPERED_EVIDENCE.txt")
    with open(tampered_path, 'w') as f:
        f.write(tampered_text)
    
    tampered_hash = compute_file_hash(tampered_path)
    
    print("\n" + "="*80)
    print("TAMPERED EVIDENCE FILE CREATED")
    print("="*80 + "\n")
    
    print(f"Filename: {os.path.basename(tampered_path)}")
    print(f"Content:  {tampered_text}")
    print(f"Path:     {tampered_path}")
    print(f"Hash:     {tampered_hash}\n")
    
    print_hash_comparison(original_hash, tampered_hash)
    
    print("\n✓ Demo files saved in:", demo_dir)


def mode_3_quick_hash():
    """Mode 3: Quick hash of a file"""
    print("\n" + "─"*80)
    print("MODE 3: Quick Hash Calculator")
    print("─"*80 + "\n")
    
    file_path = input("Enter file path: ").strip()
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}\n")
        return
    
    file_hash = compute_file_hash(file_path)
    file_size = os.path.getsize(file_path)
    
    print(f"\nFile: {os.path.basename(file_path)}")
    print(f"Size: {file_size} bytes")
    print(f"Hash: {file_hash}\n")
    
    # Copy hash to clipboard instruction
    print("✓ Hash computed!")
    print("  Copy this hash for comparison later\n")


def mode_4_evidence_files():
    """Mode 4: List and work with project evidence files"""
    print("\n" + "─"*80)
    print("MODE 4: Project Evidence Files")
    print("─"*80 + "\n")
    
    evidence_dir = "data/evidence_files"
    
    if not os.path.exists(evidence_dir):
        print(f"❌ Evidence directory not found: {evidence_dir}")
        print("   Please upload evidence to the project first.\n")
        return
    
    files = list(Path(evidence_dir).glob("*"))
    
    if not files:
        print(f"❌ No evidence files found in: {evidence_dir}\n")
        return
    
    print(f"Found {len(files)} evidence file(s):\n")
    
    for i, file_path in enumerate(files, 1):
        file_hash = compute_file_hash(str(file_path))
        file_size = os.path.getsize(file_path)
        
        # Extract hash from filename
        filename = file_path.name
        filename_hash = filename.split('_')[0]
        
        print(f"{i}. {filename}")
        print(f"   Size:          {file_size} bytes")
        print(f"   File Hash:     {file_hash}")
        print(f"   Filename Hash: {filename_hash}")
        
        if file_hash == filename_hash:
            print(f"   Status:        ✓ AUTHENTIC (file hash matches filename)")
        else:
            print(f"   Status:        ✗ TAMPERED (hashes don't match!)")
        print()


def main():
    """Main menu"""
    print_header()
    
    print("SELECT DEMONSTRATION MODE:\n")
    print("1. 📊 Compare two existing files")
    print("2. 🔧 Create & tamper with demo files")
    print("3. 🔍 Quick hash calculator")
    print("4. 📁 Check project evidence files")
    print("5. ℹ️  About this tool")
    print("6. ❌ Exit\n")
    
    choice = input("Enter choice (1-6): ").strip()
    
    if choice == "1":
        mode_1_compare_two_files()
    elif choice == "2":
        mode_2_create_demo_files()
    elif choice == "3":
        mode_3_quick_hash()
    elif choice == "4":
        mode_4_evidence_files()
    elif choice == "5":
        print("""
ABOUT THIS TOOL:
================

This tool demonstrates how SHA-256 hashing works for forensic evidence.

KEY CONCEPTS:

1. Hash Function
   - Takes any file (text, image, video, etc.)
   - Produces a unique 64-character code (fingerprint)
   - Same file = same hash every time
   - Different file (even 1 bit change) = completely different hash

2. Tampering Detection
   - Original evidence hash: abc123...
   - If someone modifies the file, hash changes to xyz789...
   - The change is OBVIOUS and IMMEDIATE
   - No way to hide hidden modifications

3. Blockchain Use
   - Each block stores evidence hash
   - Next block stores previous block's hash
   - If evidence is modified, its hash breaks the chain
   - Verification catches tampering instantly

4. Legal Admissibility
   - Officer uploads evidence (hash recorded)
   - 2 years later at trial: re-hash the evidence
   - If hash STILL MATCHES → Evidence is authentic!
   - If hash CHANGED → Evidence was tampered, inadmissible

WHY HASHING MATTERS FOR CYBERSECURITY:

✓ Proves authenticity (file hasn't changed)
✓ Detects tampering immediately
✓ Cannot forge (cryptographically secure)
✓ Cannot reverse (one-way function)
✓ Works for any file size (text, images, videos)
        """)
    elif choice == "6":
        print("Exiting...\n")
    else:
        print("Invalid choice\n")


if __name__ == "__main__":
    try:
        while True:
            main()
            try_again = input("\nRun another demonstration? (y/n): ").strip().lower()
            if try_again != 'y':
                print("\nThank you for using the Hash Verification Tool!")
                print("Remember: Hash changes = Tampering detected!\n")
                break
            print("\n" * 2)
    except KeyboardInterrupt:
        print("\n\nTool interrupted. Goodbye!\n")
    except Exception as e:
        print(f"\n❌ Error occurred: {e}\n")
