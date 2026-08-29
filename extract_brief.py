import sys
import os
import re

def extract_brief(plan_path, task_num, out_path=None):
    if not os.path.exists(plan_path):
        print(f"Plan file not found: {plan_path}")
        sys.exit(1)
        
    with open(plan_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    task_header_pattern = re.compile(rf'^#+\s+Task\s+{task_num}\b', re.IGNORECASE)
    any_task_header_pattern = re.compile(r'^#+\s+Task\s+\d+\b', re.IGNORECASE)
    
    in_target_task = False
    in_code_fence = False
    extracted_lines = []
    
    for line in lines:
        if line.strip().startswith('```'):
            in_code_fence = not in_code_fence
            
        if not in_code_fence:
            if task_header_pattern.match(line):
                in_target_task = True
                extracted_lines.append(line)
                continue
            elif any_task_header_pattern.match(line) and in_target_task:
                # Started another task
                break
                
        if in_target_task:
            extracted_lines.append(line)
            
    if not extracted_lines:
        print(f"Task {task_num} not found in {plan_path}")
        sys.exit(1)
        
    if not out_path:
        plan_abs = os.path.abspath(plan_path)
        plan_basename = os.path.splitext(os.path.basename(plan_abs))[0]
        repo_root = os.getcwd()
        out_dir = os.path.join(repo_root, '.superpowers', 'sdd', plan_basename)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, f"task-{task_num}-brief.md")
        
    with open(out_path, 'w', encoding='utf-8') as f:
        f.writelines(extracted_lines)
        
    print(f"Wrote {out_path}: {len(extracted_lines)} lines")

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python extract_brief.py <PLAN_FILE> <TASK_NUMBER> [OUT_FILE]")
        sys.exit(1)
    plan_file = sys.argv[1]
    task_num = int(sys.argv[2])
    out_file = sys.argv[3] if len(sys.argv) > 3 else None
    extract_brief(plan_file, task_num, out_file)
