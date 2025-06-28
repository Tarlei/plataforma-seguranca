#!/usr/bin/env python3
"""
Teste do Executável Final - Plataforma de Ciberseguranca
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time
import tempfile

def check_single_instance():
    """Verifica se já existe uma instância rodando"""
    lock_file = os.path.join(tempfile.gettempdir(), 'cybersecurity_final.lock')
    try:
        if os.path.exists(lock_file):
            with open(lock_file, 'r') as f:
                pid = int(f.read().strip())
            try:
                os.kill(pid, 0)
                return True  # Processo ainda está rodando
            except OSError:
                os.remove(lock_file)
                return False
        return False
    except Exception:
        return False

def create_lock_file():
    """Cria arquivo de lock com o PID atual"""
    lock_file = os.path.join(tempfile.gettempdir(), 'cybersecurity_final.lock')
    try:
        with open(lock_file, 'w') as f:
            f.write(str(os.getpid()))
        return True
    except Exception:
        return False

def remove_lock_file():
    """Remove arquivo de lock"""
    lock_file = os.path.join(tempfile.gettempdir(), 'cybersecurity_final.lock')
    try:
        if os.path.exists(lock_file):
            os.remove(lock_file)
    except Exception:
        pass

def start_backend():
    """Inicia o backend da plataforma"""
    try:
        project_path = os.path.dirname(os.path.abspath(__file__))
        backend_path = os.path.join(project_path, "api/app/main.py")
        
        if os.path.exists(backend_path):
            os.chdir(os.path.join(project_path, "api"))
            subprocess.Popen([sys.executable, backend_path])
            return "Backend iniciado com sucesso!"
        else:
            return "Erro: Backend não encontrado!"
    except Exception as e:
        return f"Erro: {str(e)}"

def start_frontend():
    """Inicia o frontend da plataforma"""
    try:
        project_path = os.path.dirname(os.path.abspath(__file__))
        frontend_path = os.path.join(project_path, "frontend")
        
        if os.path.exists(frontend_path):
            os.chdir(frontend_path)
            subprocess.Popen(["npm", "start"])
            return "Frontend iniciado com sucesso!"
        else:
            return "Erro: Frontend não encontrado!"
    except Exception as e:
        return f"Erro: {str(e)}"

def check_status():
    """Verifica o status dos serviços"""
    try:
        project_path = os.path.dirname(os.path.abspath(__file__))
        os.chdir(project_path)
        result = subprocess.run([sys.executable, "executor.py", "status"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout
        else:
            return result.stderr
    except Exception as e:
        return f"Erro: {str(e)}"

def show_main_window():
    # Verificar se já está rodando
    if check_single_instance():
        messagebox.showwarning("Aviso", "A aplicação já está rodando!")
        return

    # Criar arquivo de lock
    if not create_lock_file():
        messagebox.showerror("Erro", "Não foi possível criar arquivo de controle!")
        return

    root = tk.Tk()
    root.title("Plataforma de Ciberseguranca v3.0 - Teste")
    root.geometry("500x400")
    root.configure(bg='#1a1f2e')
    root.resizable(False, False)

    # Centralizar janela
    root.eval('tk::PlaceWindow . center')

    # Função para limpar arquivo de lock ao fechar
    def on_closing():
        remove_lock_file()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)

    # Título principal
    title_frame = tk.Frame(root, bg='#1a1f2e')
    title_frame.pack(pady=20)

    title_label = tk.Label(title_frame, text="PLATAFORMA DE CIBERSEGURANCA", 
                          font=("Arial", 18, "bold"), 
                          bg='#1a1f2e', fg='#00d4ff')
    title_label.pack()

    subtitle_label = tk.Label(title_frame, text="v3.0 - Teste de Funcionamento", 
                             font=("Arial", 12), 
                             bg='#1a1f2e', fg='#a0aec0')
    subtitle_label.pack(pady=5)

    # Frame para botões
    button_frame = tk.Frame(root, bg='#1a1f2e')
    button_frame.pack(pady=20)

    # Variável para status
    status_var = tk.StringVar()
    status_var.set("Pronto para testar")

    def run_with_status(func, button):
        def wrapper():
            if button:
                button.config(state='disabled')
            status_var.set("Executando...")
            root.update()

            def run_func():
                result = func()
                root.after(0, lambda: status_var.set(result))
                if button:
                    root.after(0, lambda: button.config(state='normal'))

            threading.Thread(target=run_func, daemon=True).start()

        return wrapper

    # Botão Backend
    backend_btn = tk.Button(button_frame, text="Testar Backend", 
                           command=run_with_status(start_backend, backend_btn), 
                           bg='#00d4ff', fg='white', 
                           font=("Arial", 14, "bold"), 
                           width=30, height=2, 
                           relief='flat', bd=0, cursor='hand2')
    backend_btn.pack(pady=10)

    # Botão Frontend
    frontend_btn = tk.Button(button_frame, text="Testar Frontend", 
                            command=run_with_status(start_frontend, frontend_btn), 
                            bg='#2d3748', fg='white', 
                            font=("Arial", 14), 
                            width=30, height=2, 
                            relief='flat', bd=0, cursor='hand2')
    frontend_btn.pack(pady=10)

    # Botão Status
    status_btn = tk.Button(button_frame, text="Verificar Status", 
                          command=run_with_status(check_status, status_btn), 
                          bg='#4a5568', fg='white', 
                          font=("Arial", 12), 
                          width=20, height=1, 
                          relief='flat', bd=0, cursor='hand2')
    status_btn.pack(pady=10)

    # Barra de status
    status_bar = tk.Label(root, textvariable=status_var, 
                         bg='#2d3748', fg='#ffffff', 
                         font=("Arial", 10), 
                         relief='sunken', bd=1)
    status_bar.pack(side='bottom', fill='x', padx=10, pady=10)

    root.mainloop()

if __name__ == "__main__":
    show_main_window() 