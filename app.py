"""
TIME CERAMICS ERP - Web Application
Flask Backend - Full Version
"""
from flask import Flask, render_template_string, request, jsonify, session, redirect, url_for, send_from_directory
import sqlite3
import os
import hashlib
import secrets
import string
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from functools import wraps

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) or '.'
if BASE_DIR == '.':
    BASE_DIR = os.getcwd()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'time_ceramics_secret_key_2026'
app.config['DATABASE'] = os.path.join(BASE_DIR, 'timeceramics.db')
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = False

# Configuración de correo - COMPLETA ESTOS DATOS
MAIL_CONFIG = {
    'servidor': 'smtp.gmail.com',  # smtp.gmail.com, smtp.office365.com, etc.
    'puerto': 587,
    'usuario': 'tu_correo@gmail.com',  # Tu correo
    'password': 'tu_password',  # Tu contraseña o App Password
    'use_tls': True
}

def enviar_correo(destinatario, asunto, cuerpo):
    """Envía correo electrónico al usuario"""
    try:
        msg = MIMEMultipart()
        msg['From'] = MAIL_CONFIG['usuario']
        msg['To'] = destinatario
        msg['Subject'] = asunto
        msg.attach(MIMEText(cuerpo, 'html'))
        
        server = smtplib.SMTP(MAIL_CONFIG['servidor'], MAIL_CONFIG['puerto'])
        if MAIL_CONFIG.get('use_tls'):
            server.starttls()
        server.login(MAIL_CONFIG['usuario'], MAIL_CONFIG['password'])
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Error enviando correo: {e}")
        return False

# Full Login HTML
LOGIN_HTML = '''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Time Ceramics - Login</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        :root { --color-rojo: #D32F2F; --color-sidebar: #1A1A1A; --color-verde: #2E7D32; }
        body { font-family: "Segoe UI", sans-serif; background: linear-gradient(135deg, #1A1A1A, #2D2D2D); min-height: 100vh; display: flex; align-items: center; justify-content: center; }
        .login-container { background: white; border-radius: 20px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); max-width: 900px; width: 90%; }
        .login-image { background: linear-gradient(135deg, #D32F2F, #1A1A1A); padding: 30px; color: white; }
        .login-form { padding: 50px 40px; }
        .brand-logo h1 { color: var(--color-rojo); font-size: 28px; }
        .brand-logo i { font-size: 48px; color: var(--color-rojo); }
        .btn-login { background: var(--color-rojo); color: white; border: none; border-radius: 10px; padding: 15px; font-weight: bold; width: 100%; }
        .btn-login:hover { background: #B71C1C; }
        @media(max-width: 768px) { .login-image { display: none; } }
    </style>
</head>
<body>
    <div class="login-container d-flex">
        <div class="login-image d-none d-md-flex flex-column justify-content-end"><h2>TIME CERAMICS</h2><p>Sistema ERP</p></div>
        <div class="login-form flex-grow-1">
            <div class="brand-logo text-center mb-4"><i class="fas fa-industry"></i><h1>TIME CERAMICS</h1><p class="text-muted">Ingresa a tu cuenta</p></div>
            <div id="alert-container"></div>
            <form id="login-form">
                <div class="mb-4"><label class="form-label">Usuario</label><input type="text" class="form-control" id="username" required></div>
                <div class="mb-4"><label class="form-label">Contraseña</label><input type="password" class="form-control" id="password" required></div>
                <button type="submit" class="btn btn-login"><i class="fas fa-sign-in-alt"></i> INGRESAR</button>
            </form>
            <div class="text-center mt-4"><button class="btn btn-link" data-bs-toggle="modal" data-bs-target="#modalUsuarios">Gestionar Usuarios</button></div>
        </div>
    </div>
    <div class="modal fade" id="modalUsuarios"><div class="modal-dialog modal-lg"><div class="modal-content">
        <div class="modal-header bg-dark text-white"><h5>Gestión de Usuarios</h5><button class="btn-close btn-close-white" data-bs-dismiss="modal"></button></div>
        <div class="modal-body"><button class="btn btn-success btn-sm mb-2" onclick="mostrarNuevoUsuario()">+ Nuevo Usuario</button>
        <table class="table" id="tabla-usuarios"><thead class="table-dark"><tr><th>Usuario</th><th>Nombre</th><th>Rol</th><th>Área</th><th>Estado</th><th>Acciones</th></tr></thead><tbody id="tbody-usuarios"></tbody></table></div>
    </div></div></div>
    <div class="modal fade" id="modalNuevoUsuario"><div class="modal-dialog"><div class="modal-content">
        <div class="modal-header"><h5>Nuevo Usuario</h5><button class="btn-close" data-bs-dismiss="modal"></button></div>
        <div class="modal-body">
            <input type="text" class="form-control mb-2" id="new-username" placeholder="Usuario">
            <input type="text" class="form-control mb-2" id="new-nombre" placeholder="Nombre completo">
            <input type="email" class="form-control mb-2" id="new-email" placeholder="Email">
            <select class="form-select mb-2" id="new-rol"><option value="jefe_area">Jefe de Área</option><option value="propietario">Propietario</option></select>
            <input type="text" class="form-control mb-2" id="new-area" placeholder="Área">
            <div class="mb-2"><label class="form-label">Contraseña (dejar vacío para generar)</label><input type="text" class="form-control" id="new-password" placeholder="Escribe la contraseña"></div>
        </div>
        <div class="modal-footer"><button class="btn btn-primary" onclick="crearUsuario()">Crear</button></div>
    </div></div></div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        const API_URL = "";
        document.getElementById("login-form").addEventListener("submit", async e => {
            e.preventDefault();
            const username = document.getElementById("username").value;
            const password = document.getElementById("password").value;
            document.getElementById("alert-container").innerHTML = "<div class='alert alert-info'>Verificando...</div>";
            try {
                const r = await fetch(API_URL + "/api/login", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({username, password}), credentials: "include"});
                const d = await r.json();
                if(r.ok){ alert("Bienvenido!"); window.location.href = "index.html"; }
                else{ document.getElementById("alert-container").innerHTML = "<div class='alert alert-danger'>" + (d.error || "Error") + "</div>"; }
            }catch(x){ document.getElementById("alert-container").innerHTML = "<div class='alert alert-danger'>Error de conexión</div>"; }
        });
        document.getElementById("modalUsuarios").addEventListener("shown.bs.modal", async () => {
            try {
                const r = await fetch(API_URL + "/api/usuarios", {credentials: "include"});
                if(!r.ok){ document.getElementById("tbody-usuarios").innerHTML = "<tr><td colspan='6'>Acceso denegado</td></tr>"; return; }
                const usuarios = await r.json();
                document.getElementById("tbody-usuarios").innerHTML = usuarios.map(u => "<tr><td>" + u.username + "</td><td>" + (u.nombre_completo||"") + "</td><td>" + u.rol + "</td><td>" + (u.area||"") + "</td><td>" + (u.activo?"Activo":"Inactivo") + "</td><td><button class='btn btn-sm btn-warning' onclick='resetPassword(" + u.id + ")'>Reset</button> <button class='btn btn-sm btn-danger' onclick='eliminarUsuario(" + u.id + ")'>X</button></td></tr>").join("");
            }catch(x){}
        });
        function mostrarNuevoUsuario(){ document.getElementById("new-username").value=""; document.getElementById("new-nombre").value=""; document.getElementById("new-email").value=""; document.getElementById("new-area").value=""; document.getElementById("new-password").value=""; new bootstrap.Modal(document.getElementById("modalNuevoUsuario")).show(); }
        async function crearUsuario(){
            const pwd = document.getElementById("new-password").value.trim();
            const data = {username: document.getElementById("new-username").value, nombre_completo: document.getElementById("new-nombre").value, email: document.getElementById("new-email").value, rol: document.getElementById("new-rol").value, area: document.getElementById("new-area").value};
            if(pwd) data.password = pwd;
            try{ const r = await fetch(API_URL + "/api/usuarios", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data), credentials: "include"}); const d = await r.json(); if(r.ok){ alert("Usuario creado.\nUsuario: " + data.username + "\nPassword: " + (pwd || d.password_temporal)); bootstrap.Modal.getInstance(document.getElementById("modalNuevoUsuario")).hide(); }else{ alert(d.error); }}catch(x){}
        }
        async function resetPassword(id){
            if(!confirm("Resetear contraseña?"))return;
            try{ const r = await fetch(API_URL + "/api/usuarios/" + id + "/reset-password", {method:"POST", credentials:"include"}); const d = await r.json(); if(r.ok)alert("Nueva: " + d.nueva_password); }catch(x){}
        }
    </script>
</body>
</html>'''

# Full Index HTML with all original features
INDEX_HTML = '''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TIME CERAMICS - ERP empresarial</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        :root { --color-rojo: #D32F2F; --color-sidebar: #1A1A1A; --color-verde: #2E7D32; --color-fondo: #F2F2F2; --color-amarillo: #F9A825; }
        * { box-sizing: border-box; }
        body { font-family: "Segoe UI", sans-serif; background-color: var(--color-fondo); min-height: 100vh; margin: 0; }
        .sidebar { width: 280px; min-height: 100vh; background-color: var(--color-sidebar); position: fixed; left: 0; top: 0; z-index: 1000; }
        .sidebar-brand { padding: 20px; text-align: center; border-bottom: 1px solid #333; }
        .sidebar-brand h1 { color: var(--color-rojo); font-size: 20px; font-weight: bold; margin: 0; }
        .sidebar-menu { padding: 20px 0; }
        .menu-item { display: block; padding: 15px 25px; color: white; text-decoration: none; transition: all 0.3s; cursor: pointer; border: none; background: none; width: 100%; text-align: left; font-size: 16px; }
        .menu-item:hover, .menu-item.active { background-color: #333; border-left: 4px solid var(--color-rojo); }
        .menu-item i { margin-right: 10px; width: 20px; }
        .sidebar-footer { position: absolute; bottom: 20px; width: 100%; padding: 0 20px; }
        .main-content { margin-left: 280px; padding: 20px; min-height: 100vh; }
        .top-bar { background: white; padding: 15px 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 20px; }
        .employee-card { background: white; border-radius: 10px; padding: 20px; margin-bottom: 15px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); display: flex; align-items: center; cursor: pointer; border: 1px solid #ddd; }
        .employee-card:hover { transform: translateY(-3px); box-shadow: 0 5px 20px rgba(0,0,0,0.15); }
        .employee-photo { width: 70px; height: 70px; border-radius: 50%; background: #e9ecef; display: flex; align-items: center; justify-content: center; margin-right: 15px; }
        .employee-info { flex: 1; min-width: 0; }
        .employee-name { font-size: 16px; font-weight: bold; color: #333; margin-bottom: 3px; }
        .employee-position { color: #666; font-size: 13px; }
        .btn-entregar { background-color: var(--color-verde); color: white; border: none; padding: 8px 16px; border-radius: 5px; cursor: pointer; font-size: 13px; }
        .btn-entregar:hover { background-color: #1B5E20; }
        .modal-header { background: var(--color-sidebar); color: white; }
        .detail-item { padding: 10px 0; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; }
        .detail-label { font-weight: bold; color: #666; }
        .inventory-table { background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .inventory-table th { background: var(--color-sidebar); color: white; padding: 12px; text-align: left; }
        .inventory-table td { padding: 12px; border-bottom: 1px solid #eee; }
        .badge-stock { padding: 4px 10px; border-radius: 20px; font-size: 11px; }
        .badge-low { background: #FFEBEE; color: var(--color-rojo); }
        .badge-ok { background: #E8F5E9; color: var(--color-verde); }
        .admin-card { background: white; border-radius: 15px; padding: 30px; text-align: center; box-shadow: 0 5px 20px rgba(0,0,0,0.1); }
        .admin-icon { font-size: 50px; color: var(--color-rojo); margin-bottom: 15px; }
        .loading { text-align: center; padding: 40px; color: #666; }
        .history-item { padding: 10px 12px; background: #f8f9fa; border-radius: 8px; margin-bottom: 8px; display: flex; align-items: center; }
        .history-item i { margin-right: 10px; color: var(--color-verde); }
        .notification { position: fixed; top: 20px; right: 20px; z-index: 9999; padding: 15px 20px; border-radius: 8px; color: white; font-weight: 500; box-shadow: 0 4px 15px rgba(0,0,0,0.2); animation: slideIn 0.3s ease; }
        .notification.success { background: var(--color-verde); }
        .notification.error { background: var(--color-rojo); }
        @keyframes slideIn { from { transform: translateX(100%); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
        .stats-card { background: white; border-radius: 10px; padding: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; }
        .stats-number { font-size: 32px; font-weight: bold; color: var(--color-rojo); }
        .stats-label { color: #666; font-size: 14px; }
        @media (max-width: 992px) { .sidebar { transform: translateX(-100%); } .sidebar.show { transform: translateX(0); } .main-content { margin-left: 0; } }
    </style>
</head>
<body>
    <div class="sidebar">
        <div class="sidebar-brand"><h1><i class="fas fa-industry"></i> TIME CERAMICS</h1></div>
        <div class="sidebar-menu">
            <button class="menu-item active" data-section="vigente" onclick="cambiarSeccion('vigente')"><i class="fas fa-users"></i> Personal Vigente</button>
            <button class="menu-item" data-section="baja" onclick="cambiarSeccion('baja')"><i class="fas fa-user-minus"></i> Historial Bajas</button>
            <button class="menu-item" data-section="inventario" onclick="cambiarSeccion('inventario')"><i class="fas fa-boxes"></i> Inventario Stock</button>
            <div style="padding: 20px 25px;"><small style="color: #888; text-transform: uppercase; font-size: 11px;">Panel de Administración</small></div>
            <button class="menu-item" data-section="admin" onclick="cambiarSeccion('admin')"><i class="fas fa-cog"></i> Centro de Mando</button>
            <button class="menu-item" data-section="reportes" onclick="cambiarSeccion('reportes')"><i class="fas fa-chart-bar"></i> Reportes</button>
        </div>
        <div class="sidebar-footer">
            <div style="padding: 10px 20px; border-top: 1px solid #333; margin-bottom: 10px;">
                <div style="color: white; font-size: 12px; font-weight: bold;" id="user-name">Admin</div>
                <div style="color: #888; font-size: 10px;" id="user-role">Propietario</div>
            </div>
            <button class="menu-item" onclick="logout()"><i class="fas fa-sign-out-alt"></i> Cerrar Sesión</button>
        </div>
    </div>
    <div class="main-content">
        <div class="top-bar d-flex justify-content-between align-items-center">
            <div class="flex-grow-1"><input type="text" class="form-control" placeholder="Buscar empleado..." id="busqueda" oninput="filtrarEmpleados()"></div>
            <button class="btn btn-primary ms-3" onclick="mostrarModalAgregar()"><i class="fas fa-plus"></i> Nuevo Empleado</button>
        </div>
        <div id="section-vigente">
            <h2 class="mb-4"><i class="fas fa-users"></i> Personal Vigente</h2>
            <div id="empleados-lista"></div>
        </div>
        <div id="section-baja" style="display:none;">
            <h2 class="mb-4"><i class="fas fa-user-minus"></i> Historial de Bajas</h2>
            <div id="empleados-baja"></div>
        </div>
        <div id="section-inventario" style="display:none;">
            <div class="d-flex justify-content-between align-items-center mb-4"><h2><i class="fas fa-boxes"></i> Inventario</h2><button class="btn btn-success" onclick="mostrarModalInventario()">+ Agregar</button></div>
            <div class="inventory-table"><table class="table mb-0"><thead><tr><th>Nombre</th><th>Categoría</th><th>Cantidad</th><th>Unidad</th><th>Mín</th><th>Estado</th><th>Acciones</th></tr></thead><tbody id="inventario-tabla"></tbody></table></div>
        </div>
        <div id="section-reportes" style="display:none;">
            <h2 class="mb-4">Reportes</h2>
            <div class="row mb-4">
                <div class="col-md-3 col-6 mb-3"><div class="stats-card"><div class="stats-number" id="stats-vigentes">0</div><div class="stats-label">Vigentes</div></div></div>
                <div class="col-md-3 col-6 mb-3"><div class="stats-card"><div class="stats-number" id="stats-bajas">0</div><div class="stats-label">Bajas</div></div></div>
                <div class="col-md-3 col-6 mb-3"><div class="stats-card"><div class="stats-number" id="stats-articulos">0</div><div class="stats-label">Artículos</div></div></div>
                <div class="col-md-3 col-6 mb-3"><div class="stats-card"><div class="stats-number" id="stats-stock">0</div><div class="stats-label">Stock Bajo</div></div></div>
            </div>
        </div>
        <div id="section-admin" style="display:none;">
            <div class="row justify-content-center">
                <div class="col-md-6">
                    <div class="admin-card">
                        <div class="admin-icon"><i class="fas fa-cogs"></i></div>
                        <h4>ADMIN HUB</h4>
                        <p class="text-muted">Gestión del Sistema</p>
                        <div class="d-grid gap-2 mt-4">
                            <button class="btn btn-primary"><i class="fas fa-file-excel"></i> Importar Excel</button>
                            <button class="btn btn-secondary"><i class="fas fa-database"></i> Respaldar Datos</button>
                            <button class="btn btn-success"><i class="fas fa-file-download"></i> Exportar</button>
                        </div>
                    </div>
                </div>
            </div>
            <div id="user-management-section" class="mt-4" style="display:none;">
                <div class="card">
                    <div class="card-header bg-dark text-white d-flex justify-content-between"><h5 class="mb-0"><i class="fas fa-users-cog"></i> Usuarios</h5><button class="btn btn-sm btn-light" onclick="mostrarModalNuevoUsuario()">+ Nuevo</button></div>
                    <div class="card-body"><table class="table table-hover"><thead><tr><th>Usuario</th><th>Nombre</th><th>Rol</th><th>Área</th><th>Estado</th><th>Acciones</th></tr></thead><tbody id="usuarios-tabla"></tbody></table></div>
                </div>
            </div>
        </div>
    </div>
    <div class="modal fade" id="modalDetalle"><div class="modal-dialog modal-lg"><div class="modal-content">
        <div class="modal-header"><h5 class="modal-title"><i class="fas fa-id-card"></i> EXPEDIENTE</h5><button class="btn-close" data-bs-dismiss="modal"></button></div>
        <div class="modal-body" id="modal-detalle-contenido"></div>
    </div></div></div>
    <div class="modal fade" id="modalEmpleado"><div class="modal-dialog"><div class="modal-content">
        <div class="modal-header"><h5 class="modal-title" id="modal-empleado-titulo">Nuevo Empleado</h5><button class="btn-close" data-bs-dismiss="modal"></button></div>
        <div class="modal-body">
            <input type="hidden" id="empleado-id">
            <div class="mb-2"><label>Nombre</label><input type="text" class="form-control" id="empleado-nombre"></div>
            <div class="mb-2"><label>Puesto</label><input type="text" class="form-control" id="empleado-puesto"></div>
            <div class="mb-2"><label>Número</label><input type="text" class="form-control" id="empleado-numero"></div>
            <div class="row"><div class="col"><div class="mb-2"><label>Zapato</label><input type="text" class="form-control" id="empleado-zapato"></div></div><div class="col"><div class="mb-2"><label>Camisa</label><input type="text" class="form-control" id="empleado-camisa"></div></div><div class="col"><div class="mb-2"><label>Pantalón</label><input type="text" class="form-control" id="empleado-pantalon"></div></div></div>
            <div class="mb-2"><label>Status</label><select class="form-select" id="empleado-status"><option value="Vigente">Vigente</option><option value="Baja">Baja</option></select></div>
        </div>
        <div class="modal-footer"><button class="btn btn-secondary" data-bs-dismiss="modal">Cancelar</button><button class="btn btn-primary" onclick="guardarEmpleado()">Guardar</button></div>
    </div></div></div>
    <div class="modal fade" id="modalInventario"><div class="modal-dialog"><div class="modal-content">
        <div class="modal-header"><h5>Agregar Artículo</h5><button class="btn-close" data-bs-dismiss="modal"></button></div>
        <div class="modal-body">
            <input type="hidden" id="inventario-id">
            <div class="mb-2"><label>Nombre</label><input type="text" class="form-control" id="inventario-nombre"></div>
            <div class="mb-2"><label>Categoría</label><select class="form-select" id="inventario-categoria"><option>EPP</option><option>Herramientas</option><option>Limpieza</option><option>Oficina</option></select></div>
            <div class="row"><div class="col"><div class="mb-2"><label>Cantidad</label><input type="number" class="form-control" id="inventario-cantidad" value="0"></div></div><div class="col"><div class="mb-2"><label>Unidad</label><input type="text" class="form-control" id="inventario-unidad"></div></div></div>
            <div class="mb-2"><label>Mínimo</label><input type="number" class="form-control" id="inventario-minimo" value="0"></div>
        </div>
        <div class="modal-footer"><button class="btn btn-secondary" data-bs-dismiss="modal">Cancelar</button><button class="btn btn-success" onclick="guardarInventario()">Guardar</button></div>
    </div></div></div>
    <div class="modal fade" id="modalEntrega"><div class="modal-dialog"><div class="modal-content">
        <div class="modal-header"><h5><i class="fas fa-box"></i> Registrar Entrega</h5><button class="btn-close" data-bs-dismiss="modal"></button></div>
        <div class="modal-body"><p>Empleado: <strong id="entrega-empleado"></strong></p>
            <div class="mb-2"><label>Equipo/EPP</label><input type="text" class="form-control" id="entrega-equipo"></div>
            <div class="mb-2"><label>Cantidad</label><input type="number" class="form-control" id="entrega-cantidad" value="1"></div>
        </div>
        <div class="modal-footer"><button class="btn btn-secondary" data-bs-dismiss="modal">Cancelar</button><button class="btn btn-success" onclick="registrarEntrega()">Registrar</button></div>
    </div></div></div>
    <div class="modal fade" id="modalUsuario"><div class="modal-dialog"><div class="modal-content">
        <div class="modal-header"><h5 id="modal-usuario-titulo">Nuevo Usuario</h5><button class="btn-close" data-bs-dismiss="modal"></button></div>
        <div class="modal-body">
            <input type="hidden" id="usuario-id">
            <div class="mb-2"><label>Usuario</label><input type="text" class="form-control" id="usuario-username"></div>
            <div class="mb-2"><label>Nombre</label><input type="text" class="form-control" id="usuario-nombre"></div>
            <div class="mb-2"><label>Email</label><input type="email" class="form-control" id="usuario-email"></div>
            <div class="row"><div class="col"><div class="mb-2"><label>Rol</label><select class="form-select" id="usuario-rol"><option value="jefe_area">Jefe de Área</option><option value="propietario">Propietario</option></select></div></div><div class="col"><div class="mb-2"><label>Área</label><input type="text" class="form-control" id="usuario-area"></div></div></div>
            <div class="mb-2"><label>Nueva Contraseña (escribir para cambiar)</label><input type="text" class="form-control" id="usuario-password" placeholder="Dejar vacío para mantener actual"></div>
        </div>
        <div class="modal-footer"><button class="btn btn-secondary" data-bs-dismiss="modal">Cancelar</button><button class="btn btn-primary" onclick="guardarUsuario()">Guardar</button></div>
    </div></div></div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        const API_URL = "";
        let empleadosCache = [], inventarioCache = [], valesCache = [], currentUser = null;
        
        function showNotification(msg, type='success'){
            const n = document.createElement('div');
            n.className = 'notification ' + type;
            n.innerHTML = '<i class="fas fa-' + (type==='success'?'check':'exclamation') + '-circle"></i> ' + msg;
            document.body.appendChild(n);
            setTimeout(() => n.remove(), 3000);
        }
        
        async function verificarAuth(){
            try{
                const r = await fetch(API_URL + '/api/me', {credentials:'include'});
                if(!r.ok){ window.location.href = 'login.html'; return; }
                currentUser = await r.json();
                document.getElementById('user-name').innerText = currentUser.nombre_completo || currentUser.username;
                document.getElementById('user-role').innerText = currentUser.rol === 'propietario' ? 'Propietario' : 'Jefe de Área';
                if(currentUser.rol === 'propietario') document.getElementById('user-management-section').style.display = 'block';
                cargarEmpleados(); cargarInventario(); cargarVales();
            }catch(x){ window.location.href = 'login.html'; }
        }
        verificarAuth();
        
        function logout(){ fetch(API_URL + '/logout').then(() => window.location.href = 'login.html'); }
        
        function cambiarSeccion(sec){
            document.querySelectorAll('.menu-item').forEach(b => b.classList.remove('active'));
            document.querySelector('[data-section="'+sec+'"]')?.classList.add('active');
            document.querySelectorAll('[id^="section-"]').forEach(s => s.style.display = 'none');
            document.getElementById('section-'+sec).style.display = 'block';
            if(sec==='vigente')cargarEmpleados('Vigente','empleados-lista');
            if(sec==='baja')cargarEmpleados('Baja','empleados-baja');
            if(sec==='inventario')cargarInventario();
            if(sec==='reportes')cargarReportes();
        }
        
        async function cargarEmpleados(status='Vigente', containerId='empleados-lista'){
            try{
                const r = await fetch(API_URL+'/api/personal?status='+status,{credentials:'include'});
                const data = await r.json();
                if(containerId==='empleados-lista')empleadosCache = data;
                const container = document.getElementById(containerId);
                if(!data.length){ container.innerHTML = '<div class="loading"><i class="fas fa-users"></i><p>No hay empleados</p></div>'; return; }
                container.innerHTML = data.map(emp => '<div class="employee-card" onclick="abrirDetalle('+emp.id+')"><div class="employee-photo"><i class="fas fa-user fa-2x text-secondary"></i></div><div class="employee-info"><div class="employee-name">'+(emp.nombre||'SIN NOMBRE')+'</div><div class="employee-position">Puesto: '+(emp.puesto||'GENERAL')+'</div></div><button class="btn-entregar" onclick="event.stopPropagation();abrirEntrega(\\''+emp.nombre+'\\')"><i class="fas fa-box"></i> ENTREGAR</button></div>').join('');
            }catch(x){}
        }
        
        function filtrarEmpleados(){
            const q = document.getElementById('busqueda').value.toLowerCase();
            const filtered = empleadosCache.filter(e => e.nombre?.toLowerCase().includes(q));
            document.getElementById('empleados-lista').innerHTML = filtered.map(emp => '<div class="employee-card" onclick="abrirDetalle('+emp.id+')"><div class="employee-photo"><i class="fas fa-user fa-2x text-secondary"></i></div><div class="employee-info"><div class="employee-name">'+(emp.nombre||'SIN NOMBRE')+'</div><div class="employee-position">Puesto: '+(emp.puesto||'GENERAL')+'</div></div><button class="btn-entregar" onclick="event.stopPropagation();abrirEntrega(\\''+emp.nombre+'\\')"><i class="fas fa-box"></i> ENTREGAR</button></div>').join('');
        }
        
        async function abrirDetalle(id){
            try{
                const [empRes, valesRes] = await Promise.all([fetch(API_URL+'/api/personal/'+id,{credentials:'include'}), fetch(API_URL+'/api/vales',{credentials:'include'})]);
                const emp = await empRes.json();
                const allVales = await valesRes.json();
                const vales = allVales.filter(v => v.empleado === emp.nombre);
                document.getElementById('modal-detalle-contenido').innerHTML = '<div class="text-center mb-4"><div class="employee-photo mx-auto" style="width:120px;height:120px;"><i class="fas fa-user fa-3x text-secondary"></i></div><h4 class="mt-3">'+emp.nombre+'</h4></div><div class="detail-item"><span class="detail-label">Puesto:</span><span>'+(emp.puesto||'N/A')+'</span></div><div class="detail-item"><span class="detail-label">Número:</span><span>'+(emp.numero_empleado||'N/A')+'</span></div><div class="detail-item"><span class="detail-label">Zapato:</span><span>'+(emp.zapato||'N/A')+'</span></div><div class="detail-item"><span class="detail-label">Camisa:</span><span>'+(emp.camisa||'N/A')+'</span></div><div class="detail-item"><span class="detail-label">Pantalón:</span><span>'+(emp.pantalon||'N/A')+'</span></div><h5 class="mt-4 mb-3"><i class="fas fa-history"></i> Historial</h5><div style="max-height:200px;overflow-y:auto;">'+(vales.length?vales.map(v => '<div class="history-item"><i class="fas fa-box"></i><span>'+v.equipo+' | '+v.fecha+'</span></div>').join(''):'<p class="text-muted">Sin entregas</p>')+'</div><div class="mt-4 d-flex gap-2"><button class="btn btn-primary flex-grow-1" onclick="editarEmpleado('+emp.id+')"><i class="fas fa-edit"></i> Editar</button><button class="btn btn-danger flex-grow-1" onclick="eliminarEmpleado('+emp.id+')"><i class="fas fa-trash"></i> Eliminar</button></div>';
                new bootstrap.Modal(document.getElementById('modalDetalle')).show();
            }catch(x){}
        }
        
        async function cargarInventario(){
            try{
                const r = await fetch(API_URL+'/api/inventario',{credentials:'include'});
                inventarioCache = await r.json();
                const tbody = document.getElementById('inventario-tabla');
                if(!inventarioCache.length){ tbody.innerHTML = '<tr><td colspan="7" class="text-center">Sin inventario</td></tr>'; return; }
                tbody.innerHTML = inventarioCache.map(i => '<tr><td>'+i.nombre+'</td><td>'+(i.categoria||'')+'</td><td>'+i.cantidad+'</td><td>'+(i.unidad||'')+'</td><td>'+(i.minimo||0)+'</td><td><span class="badge-stock '+(i.cantidad<=i.minimo?'badge-low':'badge-ok')+'">'+(i.cantidad<=i.minimo?'Stock Bajo':'OK')+'</span></td><td><button class="btn btn-sm btn-primary" onclick="editarInventario('+i.id+')"><i class="fas fa-edit"></i></button> <button class="btn btn-sm btn-danger" onclick="eliminarInventario('+i.id+')"><i class="fas fa-trash"></i></button></td></tr>').join('');
            }catch(x){}
        }
        
        async function cargarVales(){
            try{ const r = await fetch(API_URL+'/api/vales',{credentials:'include'}); valesCache = await r.json(); }catch(x){ valesCache = []; }
        }
        
        async function cargarReportes(){
            try{
                const [empR, invR, valR] = await Promise.all([fetch(API_URL+'/api/personal',{credentials:'include'}), fetch(API_URL+'/api/inventario',{credentials:'include'}), fetch(API_URL+'/api/vales',{credentials:'include'})]);
                const emp = await empR.json(), inv = await invR.json(), val = await valR.json();
                document.getElementById('stats-vigentes').innerText = emp.filter(e => e.status==='Vigente').length;
                document.getElementById('stats-bajas').innerText = emp.filter(e => e.status==='Baja').length;
                document.getElementById('stats-articulos').innerText = inv.length;
                document.getElementById('stats-stock').innerText = inv.filter(i => i.cantidad<=i.minimo).length;
            }catch(x){}
        }
        
        function mostrarModalAgregar(){ document.getElementById('empleado-id').value=''; document.getElementById('modal-empleado-titulo').innerText='Nuevo Empleado'; new bootstrap.Modal(document.getElementById('modalEmpleado')).show(); }
        function mostrarModalInventario(){ document.getElementById('inventario-id').value=''; new bootstrap.Modal(document.getElementById('modalInventario')).show(); }
        function mostrarModalNuevoUsuario(){ document.getElementById('usuario-id').value=''; document.getElementById('usuario-username').value=''; document.getElementById('usuario-nombre').value=''; document.getElementById('usuario-email').value=''; document.getElementById('usuario-area').value=''; document.getElementById('usuario-password').value=''; document.getElementById('modal-usuario-titulo').innerText='Nuevo Usuario'; new bootstrap.Modal(document.getElementById('modalUsuario')).show(); }
        
        function abrirEntrega(nombre){ document.getElementById('entrega-empleado').innerText=nombre; new bootstrap.Modal(document.getElementById('modalEntrega')).show(); }
        
        async function guardarEmpleado(){
            const id = document.getElementById('empleado-id').value;
            const data = {nombre: document.getElementById('empleado-nombre').value, puesto: document.getElementById('empleado-puesto').value, numero_empleado: document.getElementById('empleado-numero').value, zapato: document.getElementById('empleado-zapato').value, camisa: document.getElementById('empleado-camisa').value, pantalon: document.getElementById('empleado-pantalon').value, status: document.getElementById('empleado-status').value};
            if(!data.nombre){ showNotification('El nombre es obligatorio','error'); return; }
            try{ const method=id?'PUT':'POST'; const url=id?API_URL+'/api/personal/'+id:API_URL+'/api/personal'; await fetch(url,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(data),credentials:'include'}); bootstrap.Modal.getInstance(document.getElementById('modalEmpleado')).hide(); cargarEmpleados(); showNotification(id?'Actualizado':'Creado','success'); }catch(x){ showNotification('Error','error'); }
        }
        
        async function guardarInventario(){
            const id = document.getElementById('inventario-id').value;
            const data = {nombre: document.getElementById('inventario-nombre').value, categoria: document.getElementById('inventario-categoria').value, cantidad: parseInt(document.getElementById('inventario-cantidad').value)||0, unidad: document.getElementById('inventario-unidad').value, minimo: parseInt(document.getElementById('inventario-minimo').value)||0};
            if(!data.nombre){ showNotification('El nombre es obligatorio','error'); return; }
            try{ const method=id?'PUT':'POST'; const url=id?API_URL+'/api/inventario/'+id:API_URL+'/api/inventario'; await fetch(url,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(data),credentials:'include'}); bootstrap.Modal.getInstance(document.getElementById('modalInventario')).hide(); cargarInventario(); cargarReportes(); showNotification(id?'Actualizado':'Creado','success'); }catch(x){ showNotification('Error','error'); }
        }
        
        async function registrarEntrega(){
            const nombre = document.getElementById('entrega-empleado').innerText;
            const equipo = document.getElementById('entrega-equipo').value;
            const cantidad = parseInt(document.getElementById('entrega-cantidad').value)||1;
            if(!equipo){ showNotification('Especifica el equipo','error'); return; }
            try{ await fetch(API_URL+'/api/vales',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({empleado:nombre,equipo:equipo,cantidad:cantidad}),credentials:'include'}); bootstrap.Modal.getInstance(document.getElementById('modalEntrega')).hide(); cargarVales(); showNotification('Entrega registrada','success'); }catch(x){ showNotification('Error','error'); }
        }
        
        async function editarEmpleado(id){
            try{ const r = await fetch(API_URL+'/api/personal/'+id,{credentials:'include'}); const e = await r.json(); document.getElementById('empleado-id').value=e.id; document.getElementById('empleado-nombre').value=e.nombre||''; document.getElementById('empleado-puesto').value=e.puesto||''; document.getElementById('empleado-numero').value=e.numero_empleado||''; document.getElementById('empleado-zapato').value=e.zapato||''; document.getElementById('empleado-camisa').value=e.camisa||''; document.getElementById('empleado-pantalon').value=e.pantalon||''; document.getElementById('empleado-status').value=e.status||'Vigente'; document.getElementById('modal-empleado-titulo').innerText='Editar Empleado'; bootstrap.Modal.getInstance(document.getElementById('modalDetalle')).hide(); new bootstrap.Modal(document.getElementById('modalEmpleado')).show(); }catch(x){}
        }
        
        function editarInventario(id){
            const i = inventarioCache.find(x => x.id === id);
            if(i){ document.getElementById('inventario-id').value=i.id; document.getElementById('inventario-nombre').value=i.nombre; document.getElementById('inventario-categoria').value=i.categoria; document.getElementById('inventario-cantidad').value=i.cantidad; document.getElementById('inventario-unidad').value=i.unidad; document.getElementById('inventario-minimo').value=i.minimo; new bootstrap.Modal(document.getElementById('modalInventario')).show(); }
        }
        
        async function eliminarEmpleado(id){
            if(!confirm('¿Eliminar?'))return;
            try{ await fetch(API_URL+'/api/personal/'+id,{method:'DELETE',credentials:'include'}); bootstrap.Modal.getInstance(document.getElementById('modalDetalle')).hide(); cargarEmpleados(); showNotification('Eliminado','success'); }catch(x){}
        }
        
        async function eliminarInventario(id){
            if(!confirm('¿Eliminar?'))return;
            try{ await fetch(API_URL+'/api/inventario/'+id,{method:'DELETE',credentials:'include'}); cargarInventario(); showNotification('Eliminado','success'); }catch(x){}
        }
        
        async function guardarUsuario(){
            const id = document.getElementById('usuario-id').value;
            const pwd = document.getElementById('usuario-password').value.trim();
            const data = {username: document.getElementById('usuario-username').value, nombre_completo: document.getElementById('usuario-nombre').value, email: document.getElementById('usuario-email').value, rol: document.getElementById('usuario-rol').value, area: document.getElementById('usuario-area').value};
            if(pwd) data.password = pwd;
            try{ const method=id?'PUT':'POST'; const url=id?API_URL+'/api/usuarios/'+id:API_URL+'/api/usuarios'; const r = await fetch(url,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(data),credentials:'include'}); const d = await r.json(); if(r.ok){ alert(id?'Actualizado':'Usuario creado. Password: '+(pwd||d.password_temporal)); bootstrap.Modal.getInstance(document.getElementById('modalUsuario')).hide(); }else{ alert(d.error); }}catch(x){}
        }
        
        async function eliminarUsuario(id){
            if(!confirm('¿Eliminar usuario?'))return;
            try{ const r = await fetch(API_URL+'/api/usuarios/'+id,{method:'DELETE',credentials:'include'}); if(r.ok){ alert('Usuario eliminado'); }else{ alert('Error al eliminar'); }}catch(x){}
        }
    </script>
</body>
</html>'''

def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, email TEXT, rol TEXT, nombre_completo TEXT, area TEXT, activo INTEGER DEFAULT 1)''')
    cursor.execute("SELECT id FROM usuarios WHERE username = 'admin'")
    if not cursor.fetchone():
        pwd = hashlib.sha256('admin123'.encode()).hexdigest()
        cursor.execute("INSERT INTO usuarios (username, password, email, rol, nombre_completo, area) VALUES (?, ?, ?, ?, ?, ?)", ('admin', pwd, 'admin@timeceramics.com', 'propietario', 'Administrador', 'Gerencia'))
    cursor.execute('''CREATE TABLE IF NOT EXISTS personal (id INTEGER PRIMARY KEY, nombre TEXT, puesto TEXT, numero_empleado TEXT, status TEXT DEFAULT 'Vigente', foto TEXT, zapato TEXT, camisa TEXT, pantalon TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS vales (id INTEGER PRIMARY KEY, empleado TEXT, equipo TEXT, fecha TEXT, cantidad INTEGER DEFAULT 1, registrado_por TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS inventario (id INTEGER PRIMARY KEY, nombre TEXT, categoria TEXT, cantidad INTEGER DEFAULT 0, unidad TEXT, minimo INTEGER DEFAULT 0)''')
    conn.commit()
    conn.close()

def hash_password(pwd): return hashlib.sha256(pwd.encode()).hexdigest()

def generate_password(length=10):
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session: return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def propietario_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session: return redirect(url_for('login'))
        if session.get('rol') != 'propietario': return jsonify({'error': 'Acceso denegado'}), 403
        return f(*args, **kwargs)
    return decorated

@app.route('/')
def index():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template_string(INDEX_HTML, usuario=session)

@app.route('/login')
@app.route('/login.html')
@app.route('/login.html/')
def login():
    return render_template_string(LOGIN_HTML)

@app.route('/index.html')
def index_html():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template_string(INDEX_HTML, usuario=session)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    if not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Usuario y contraseña requeridos'}), 400
    pwd_hash = hash_password(data['password'])
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE username = ? AND password = ? AND activo = 1", (data['username'], pwd_hash))
    user = cursor.fetchone()
    conn.close()
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['rol'] = user['rol']
        session['nombre_completo'] = user['nombre_completo']
        return jsonify({'message': 'OK', 'user': dict(user)})
    return jsonify({'error': 'Credenciales inválidas'}), 401

@app.route('/api/me', methods=['GET'])
def get_current_user():
    if 'user_id' not in session: return jsonify({'error': 'No autenticado'}), 401
    return jsonify({'user_id': session.get('user_id'), 'username': session.get('username'), 'rol': session.get('rol'), 'nombre_completo': session.get('nombre_completo')})

@app.route('/api/usuarios', methods=['GET'])
@propietario_required
def get_usuarios():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM usuarios ORDER BY nombre_completo')
    return jsonify([dict(row) for row in cursor.fetchall()])

@app.route('/api/usuarios', methods=['POST'])
@propietario_required
def create_usuario():
    data = request.json
    pwd = data.get('password') or generate_password()
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO usuarios (username, password, email, rol, nombre_completo, area) VALUES (?, ?, ?, ?, ?, ?)",
            (data.get('username'), hash_password(pwd), data.get('email'), data.get('rol','jefe_area'), data.get('nombre_completo'), data.get('area')))
        conn.commit()
        return jsonify({'id': cursor.lastrowid, 'password_temporal': pwd})
    except:
        return jsonify({'error': 'Usuario ya existe'}), 400
    finally:
        conn.close()

@app.route('/api/usuarios/<int:id>', methods=['PUT'])
@propietario_required
def update_usuario(id):
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    pwd = data.get('nueva_password')
    if pwd:
        cursor.execute("UPDATE usuarios SET email=?, rol=?, nombre_completo=?, area=?, password=? WHERE id=?", (data.get('email'), data.get('rol'), data.get('nombre_completo'), data.get('area'), hash_password(pwd), id))
    else:
        cursor.execute("UPDATE usuarios SET email=?, rol=?, nombre_completo=?, area=? WHERE id=?", (data.get('email'), data.get('rol'), data.get('nombre_completo'), data.get('area'), id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Actualizado'})

@app.route('/api/usuarios/<int:id>/reset-password', methods=['POST'])
@propietario_required
def reset_password(id):
    pwd = generate_password()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE usuarios SET password = ? WHERE id = ?", (hash_password(pwd), id))
    conn.commit()
    conn.close()
    return jsonify({'nueva_password': pwd})

@app.route('/api/usuarios/<int:id>', methods=['DELETE'])
@propietario_required
def delete_usuario(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usuarios WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Usuario eliminado'})

@app.route('/api/personal', methods=['GET'])
def get_personal():
    conn = get_db()
    cursor = conn.cursor()
    status = request.args.get('status', 'Vigente')
    cursor.execute("SELECT * FROM personal WHERE status = ? ORDER BY nombre", (status,))
    return jsonify([dict(row) for row in cursor.fetchall()])

@app.route('/api/personal/<int:id>', methods=['GET'])
def get_one_personal():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM personal WHERE id = ?", (request.view_args['id'],))
    row = cursor.fetchone()
    conn.close()
    if row: return jsonify(dict(row))
    return jsonify({'error': 'No encontrado'}), 404

@app.route('/api/personal', methods=['POST'])
@login_required
def create_personal():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO personal (nombre, puesto, numero_empleado, status, zapato, camisa, pantalon) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (data.get('nombre'), data.get('puesto'), data.get('numero_empleado'), data.get('status','Vigente'), data.get('zapato'), data.get('camisa'), data.get('pantalon')))
    conn.commit()
    conn.close()
    return jsonify({'id': cursor.lastrowid})

@app.route('/api/personal/<int:id>', methods=['PUT'])
@login_required
def update_personal(id):
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE personal SET nombre=?, puesto=?, numero_empleado=?, status=?, zapato=?, camisa=?, pantalon=? WHERE id=?",
        (data.get('nombre'), data.get('puesto'), data.get('numero_empleado'), data.get('status'), data.get('zapato'), data.get('camisa'), data.get('pantalon'), id))
    conn.commit()
    conn.close()
    return jsonify({'OK': True})

@app.route('/api/personal/<int:id>', methods=['DELETE'])
@propietario_required
def delete_personal(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM personal WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Eliminado'})

@app.route('/api/personal/buscar', methods=['GET'])
def buscar_personal():
    q = request.args.get('q','')
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM personal WHERE nombre LIKE ?", (f'%{q}%',))
    return jsonify([dict(row) for row in cursor.fetchall()])

@app.route('/api/inventario', methods=['GET'])
def get_inventario():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM inventario ORDER BY nombre")
    return jsonify([dict(row) for row in cursor.fetchall()])

@app.route('/api/inventario', methods=['POST'])
@login_required
def create_inventario():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO inventario (nombre, categoria, cantidad, unidad, minimo) VALUES (?, ?, ?, ?, ?)",
        (data.get('nombre'), data.get('categoria'), data.get('cantidad',0), data.get('unidad'), data.get('minimo',0)))
    conn.commit()
    conn.close()
    return jsonify({'id': cursor.lastrowid})

@app.route('/api/inventario/<int:id>', methods=['PUT'])
@login_required
def update_inventario(id):
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE inventario SET nombre=?, categoria=?, cantidad=?, unidad=?, minimo=? WHERE id=?",
        (data.get('nombre'), data.get('categoria'), data.get('cantidad'), data.get('unidad'), data.get('minimo'), id))
    conn.commit()
    conn.close()
    return jsonify({'OK': True})

@app.route('/api/inventario/<int:id>', methods=['DELETE'])
@propietario_required
def delete_inventario(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM inventario WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Eliminado'})

@app.route('/api/vales', methods=['GET'])
def get_vales():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vales ORDER BY fecha DESC")
    return jsonify([dict(row) for row in cursor.fetchall()])

@app.route('/api/vales', methods=['POST'])
@login_required
def create_vale():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    fecha = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("INSERT INTO vales (empleado, equipo, fecha, cantidad, registrado_por) VALUES (?, ?, ?, ?, ?)",
        (data.get('empleado'), data.get('equipo'), fecha, data.get('cantidad',1), session.get('nombre_completo','Sistema')))
    conn.commit()
    conn.close()
    return jsonify({'id': cursor.lastrowid})

@app.route('/api/debug/crear-admin', methods=['GET'])
def crear_admin():
    """Ruta para crear admin si no existe"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM usuarios WHERE username = 'admin'")
    if not cursor.fetchone():
        pwd = hashlib.sha256('admin123'.encode()).hexdigest()
        cursor.execute("INSERT INTO usuarios (username, password, email, rol, nombre_completo, area) VALUES (?, ?, ?, ?, ?, ?)", 
            ('admin', pwd, 'admin@timeceramics.com', 'propietario', 'Administrador', 'Gerencia'))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Admin creado', 'password': 'admin123'})
    conn.close()
    return jsonify({'message': 'Admin ya existe', 'password': 'admin123'})

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
