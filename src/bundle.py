import os

def combine_project_files(root_dir, output_file):
    ignored_dirs = {'.venv', 'venv', '__pycache__', '.git', 'node_modules', '.idea', '.vscode'}
    # امتدادات الملفات التي تريد تضمينها (عدلها حسب لغات مشروعك)
    valid_extensions = ('.py', '.json', '.md', '.html', '.css', '.js', '.ts', '.yaml', '.yml', '.ini')
    
    with open(output_file, 'w', encoding='utf-8') as outfile:
        # كتابة شجرة مبسطة للمشروع في البداية
        outfile.write("========================================\n")
        outfile.write("PROJECT STRUCTURE:\n")
        outfile.write("========================================\n")
        
        for root, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in ignored_dirs]
            for file in files:
                if file.endswith(valid_extensions):
                    rel_path = os.path.relpath(os.path.join(root, file), root_dir)
                    outfile.write(f"- {rel_path}\n")
                    
        outfile.write("\n\n")

        # كتابة محتوى الملفات
        for root, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in ignored_dirs]
            for file in files:
                if file.endswith(valid_extensions):
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, root_dir)
                    
                    outfile.write(f"\n{'='*50}\n")
                    outfile.write(f"FILE: {relative_path}\n")
                    outfile.write(f"{'='*50}\n\n")
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as infile:
                            outfile.write(infile.read())
                    except Exception as e:
                        outfile.write(f"[Error reading file {relative_path}: {e}]\n")
                    outfile.write("\n")

if __name__ == "__main__":
    combine_project_files('.', 'project_context.txt')
    print("Done! 'project_context.txt' has been generated successfully.")