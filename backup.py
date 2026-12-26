from pathlib import Path
import shutil

def check_backup(backup_dir):
    return backup_dir.is_dir()

def check_file(root_dir):
    files = []

    for item in root_dir.iterdir():
        if item.is_file():
            files.append(item)

    return files

def copy_backup(files, backup_dir):
    for file in files:
        shutil.copy2(file, backup_dir / file.name)

def main():
    root_dir = Path.cwd()
    backup_dir = root_dir/ "backup"

    if backup_dir.exists() and not check_backup(backup_dir):
        raise NotADirectoryError(f"Backup path is not a directory: {backup_dir}")

    if not check_backup(backup_dir):
        backup_dir.mkdir()
        print("Backup directory created")
    else:
        print("Backup directory already exists")

    root_file = check_file(root_dir)

    copy_backup(root_file,backup_dir)
    print("All files copied to backup")

if __name__ == "__main__":
    main()
