from src.scanner import scan_files

def main():
    directory_path = input("Enter the directory path to scan: ")
    files_metadata = scan_files(directory_path)

    for file_path, metadata in files_metadata.items():
        print(f"File: {file_path}")
        print(f"  Type: {metadata['file_type']}")
        print(f"  Size: {metadata['file_size']} bytes")
        print(f"  Created: {metadata['creation_date']}")
        print(f"  Modified: {metadata['modification_date']}")

if __name__ == "__main__":
    main()