import os
import sys
import time
import paramiko
from helpers import sftp_mkdir_p, should_exclude, format_size, format_time

def run_deployment_thread_action(app):
    """Coupled logic performing SFTP sync and SSH command execution in background thread."""
    ssh_conf = app.config["ssh"]
    paths_conf = app.config["paths"]
    exclude_patterns = app.config.get("options", {}).get("exclude_patterns", [])
    post_commands = app.config.get("commands", [])
    
    host = ssh_conf.get("host")
    port = int(ssh_conf.get("port", 22))
    username = ssh_conf.get("username")
    password = ssh_conf.get("password")
    
    local_root = os.path.abspath(paths_conf.get("local_source_path", "."))
    remote_root = paths_conf.get("remote_target_path")
    
    app.log_safe("==================================================\n", "info")
    app.log_safe(f"🤖 {app.get_txt('title')}...\n", "info")
    app.log_safe(f"Local Path:  {local_root}\n", "info")
    app.log_safe(f"Remote Path: {remote_root}\n", "info")
    app.log_safe(f"Target Host: {host}:{port}\n", "info")
    app.log_safe("==================================================\n\n", "info")
    
    ssh_client = None
    sftp = None
    
    try:
        # 1. Connect
        ssh_client = paramiko.SSHClient()
        ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh_client.connect(hostname=host, port=port, username=username, password=password, timeout=15)
        sftp = ssh_client.open_sftp()
        
        app.log_safe("✓ Connection established successfully!\n\n", "success")
        
        if app.cancel_requested:
            raise Exception("Deployment cancelled by user.")
            
        sftp_mkdir_p(sftp, remote_root)
        
        # Update Loader Text
        app.after(0, lambda: app.loading_overlay.message_lbl.configure(text=app.get_txt("scanning")))
        app.set_glow_state_safe("connecting")
        
        # 2. Scanning files
        files_to_upload = []
        total_upload_bytes = 0
        ignored_count = 0
        skipped_count = 0
        total_files_count = 0
        
        for root_dir, dirs, files in os.walk(local_root):
            if app.cancel_requested:
                raise Exception("Deployment cancelled by user.")
                
            for file in files:
                if app.cancel_requested:
                    raise Exception("Deployment cancelled by user.")
                    
                total_files_count += 1
                local_file_path = os.path.join(root_dir, file)
                relative_path = os.path.relpath(local_file_path, local_root)
                
                if should_exclude(local_file_path, relative_path, exclude_patterns):
                    ignored_count += 1
                    continue
                    
                remote_file_path = os.path.join(remote_root, relative_path).replace("\\", "/")
                
                local_stat = os.stat(local_file_path)
                local_size = local_stat.st_size
                local_mtime = int(local_stat.st_mtime)
                
                remote_exists = False
                remote_size = -1
                remote_mtime = -1
                
                try:
                    r_stat = sftp.stat(remote_file_path)
                    remote_exists = True
                    remote_size = r_stat.st_size
                    remote_mtime = r_stat.st_mtime
                except IOError:
                    pass
                    
                need_upload = False
                action_type = "NEW"
                
                if not remote_exists:
                    need_upload = True
                    action_type = "NEW"
                elif local_size != remote_size:
                    need_upload = True
                    action_type = "UPDATE"
                elif local_mtime > remote_mtime + 2:
                    need_upload = True
                    action_type = "UPDATE"
                    
                if need_upload:
                    files_to_upload.append({
                        "local_path": local_file_path,
                        "remote_path": remote_file_path,
                        "relative_path": relative_path,
                        "size": local_size,
                        "mtime": local_mtime,
                        "action": action_type
                    })
                    total_upload_bytes += local_size
                else:
                    skipped_count += 1
                    
        # Populate Plan Frame & Hide Overlay
        app.after(0, lambda f=files_to_upload: app.panels["console"].update_deployment_plan_ui(f))
        app.after(0, app.hide_loading_overlay)
        
        app.log_safe(f"Scan complete: Found {total_files_count} total files.\n", "info")
        app.log_safe(f" -> Queue size:       {len(files_to_upload)} files ({format_size(total_upload_bytes)})\n", "warning")
        app.log_safe(f" -> Skip / Ignored:   {skipped_count} up-to-date, {ignored_count} ignored\n\n", "info")
        
        # 3. File Upload Process
        if files_to_upload:
            app.set_glow_state_safe("uploading")
            bytes_uploaded_completed = 0
            start_time = time.time()
            
            for idx, file_item in enumerate(files_to_upload):
                if app.cancel_requested:
                    raise Exception("Deployment cancelled by user.")
                    
                rel_path = file_item["relative_path"]
                local_path = file_item["local_path"]
                remote_path = file_item["remote_path"]
                local_size = file_item["size"]
                local_mtime = file_item["mtime"]
                action_type = file_item["action"]
                
                app.log_safe(f"[{action_type}] Uploading: {rel_path} ({format_size(local_size)})...\n", "info")
                app.set_current_file_safe(f"Current File ({idx+1}/{len(files_to_upload)}): {rel_path}")
                
                sftp_mkdir_p(sftp, os.path.dirname(remote_path))
                
                def sftp_callback(transferred, total):
                    if app.cancel_requested:
                        raise IOError("Transfer cancelled.")
                        
                    current_global_transferred = bytes_uploaded_completed + transferred
                    elapsed = time.time() - start_time
                    speed = current_global_transferred / elapsed if elapsed > 0 else 0
                    eta = (total_upload_bytes - current_global_transferred) / speed if speed > 0 else 0
                    ratio = current_global_transferred / total_upload_bytes if total_upload_bytes > 0 else 1.0
                    
                    app.update_progress_safe(
                        percentage=ratio,
                        speed_str=f"Speed: {format_size(speed)}/s",
                        eta_str=f"ETA: {format_time(eta)}",
                        progress_val=ratio,
                        transferred_str=f"{format_size(current_global_transferred)} / {format_size(total_upload_bytes)}",
                        elapsed_val=format_time(elapsed)
                    )
                    
                try:
                    sftp.put(local_path, remote_path, callback=sftp_callback)
                    sftp.utime(remote_path, (local_mtime, local_mtime))
                    bytes_uploaded_completed += local_size
                except Exception as e:
                    if app.cancel_requested:
                        raise Exception("Deployment cancelled by user.")
                    raise e
            
            app.log_safe("\n✓ All files uploaded successfully!\n\n", "success")
        else:
            app.log_safe("No files required upload. Server is already up-to-date!\n\n", "success")
            app.update_progress_safe(1.0, "Speed: 0 B/s", "ETA: 00:00", 1.0, f"0 B / 0 B", "00:00")
            app.set_current_file_safe("Current File: None")
            
        sftp.close()
        sftp = None
        
        # 4. Post-Upload Commands
        if post_commands:
            app.set_glow_state_safe("executing")
            app.log_safe("==================================================\n", "warning")
            app.log_safe("📜 Running Post-Installation Commands...\n", "warning")
            app.log_safe("==================================================\n\n", "warning")
            
            for idx, cmd in enumerate(post_commands):
                if app.cancel_requested:
                    raise Exception("Deployment cancelled by user.")
                    
                app.log_safe(f"[{idx+1}/{len(post_commands)}] execute: {cmd}\n", "cmd")
                
                stdin, stdout, stderr = ssh_client.exec_command(cmd)
                channel = stdout.channel
                
                while not channel.exit_status_ready():
                    if app.cancel_requested:
                        channel.close()
                        raise Exception("Deployment cancelled by user.")
                        
                    if channel.recv_ready():
                        output_chunk = channel.recv(4096).decode('utf-8', errors='replace')
                        app.log_safe(output_chunk, "normal")
                        
                    if channel.recv_stderr_ready():
                        err_chunk = channel.recv_stderr(4096).decode('utf-8', errors='replace')
                        app.log_safe(err_chunk, "error")
                        
                    time.sleep(0.05)
                    
                while channel.recv_ready():
                    output_chunk = channel.recv(4096).decode('utf-8', errors='replace')
                    app.log_safe(output_chunk, "normal")
                while channel.recv_stderr_ready():
                    err_chunk = channel.recv_stderr(4096).decode('utf-8', errors='replace')
                    app.log_safe(err_chunk, "error")
                    
                exit_code = channel.recv_exit_status()
                
                if exit_code != 0:
                    app.log_safe(f"\n❌ Command failed with exit code {exit_code}\n\n", "error")
                    raise Exception(f"Post-deploy command '{cmd}' failed (exit code {exit_code}).")
                else:
                    app.log_safe("✓ Command finished successfully.\n\n", "success")
        
        app.log_safe("==================================================\n", "success")
        app.log_safe("🎉 Deployment Completed Successfully!\n", "success")
        app.log_safe("==================================================\n", "success")
        app.set_glow_state_safe("success")
        app.after(0, lambda: app.show_dialog(app.get_txt("title"), app.get_txt("success"), "success"))
        
    except Exception as e:
        app.after(0, app.hide_loading_overlay)
        err_msg = str(e)
        app.log_safe(f"\n❌ Deployment Error: {err_msg}\n", "error")
        app.log_safe("==================================================\n", "error")
        app.log_safe("Deployment Process Terminated.\n", "error")
        app.log_safe("==================================================\n", "error")
        
        if "cancelled" in err_msg.lower():
            app.set_glow_state_safe("cancelled")
            app.after(0, lambda: app.show_dialog(app.get_txt("title"), app.get_txt("cancelled"), "warning"))
        else:
            app.set_glow_state_safe("failed")
            app.after(0, lambda: app.show_dialog(app.get_txt("title"), f"{app.get_txt('failed')} - {err_msg}", "error"))
            
    finally:
        if sftp:
            try:
                sftp.close()
            except:
                pass
        if ssh_client:
            try:
                ssh_client.close()
            except:
                pass
        app.after(0, app.reset_ui_after_deploy)
