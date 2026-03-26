from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort
from models import db, SystemSetting, Unit, UserRole, User, AccountStatus, DriverStatus
import json
import uuid

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.before_request
def require_admin():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    role = session.get('user_role', '')
    if role not in [UserRole.LOCAL_MGR_L3, UserRole.AUDITOR_L4, UserRole.ADMIN_L5]:
        flash('Acesso restrito. Área Administrativa.', 'danger')
        return redirect(url_for('dashboard.index'))
    # Bloquear POST para Auditores
    if request.method == 'POST' and role == UserRole.AUDITOR_L4:
        flash('Auditores (L4) possuem apenas acesso de leitura e consultas.', 'warning')
        return redirect(request.referrer or url_for('admin.emails'))

@admin_bp.route('/settings')
def settings():
    return redirect(url_for('admin.emails'))

@admin_bp.route('/settings/emails', methods=['GET', 'POST'])
def emails():
    if session.get('user_role') == UserRole.LOCAL_MGR_L3:
        flash('Configurações de E-mail são restritas ao Administrador.', 'warning')
        return redirect(url_for('admin.users'))
        
    allowed_emails_setting = SystemSetting.query.filter_by(key='allowed_registration_emails').first()
    if not allowed_emails_setting:
        allowed_emails_setting = SystemSetting(key='allowed_registration_emails', value=[])
        db.session.add(allowed_emails_setting)
        db.session.commit()

    if request.method == 'POST':
        emails_raw = request.form.get('allowed_emails', '')
        # Converter string separada por vírgula em lista, removendo espaços
        emails_list = [e.strip().lower() for e in emails_raw.split(',') if e.strip()]
        allowed_emails_setting.value = emails_list
        db.session.commit()
        flash('Restrições de e-mail atualizadas com sucesso!', 'success')
        return redirect(url_for('admin.emails'))

    return render_template('admin/tab_emails.html', 
                           active_tab='emails',
                           allowed_emails=','.join(allowed_emails_setting.value))

@admin_bp.route('/settings/units', methods=['GET'])
def list_units():
    if session.get('user_role') == UserRole.LOCAL_MGR_L3:
        flash('Gestão de Unidades é restrita ao Administrador.', 'warning')
        return redirect(url_for('admin.users'))
        
    active_units = Unit.query.filter_by(is_active=True).order_by(Unit.name).all()
    inactive_units = Unit.query.filter_by(is_active=False).order_by(Unit.name).all()
    return render_template('admin/tab_units.html', active_tab='units', active=active_units, inactive=inactive_units)

@admin_bp.route('/settings/units/action', methods=['POST'])
def units_action():
    action = request.form.get('action')
    name = request.form.get('name')
    unit_id = request.form.get('unit_id')
    
    if action == 'create' and name:
        new_unit = Unit(name=name)
        db.session.add(new_unit)
        db.session.commit()
        flash(f'Unidade "{name}" cadastrada com sucesso!', 'success')
    
    elif action == 'edit' and unit_id and name:
        unit = Unit.query.get_or_404(unit_id)
        old_name = unit.name
        unit.name = name
        db.session.commit()
        flash(f'Unidade "{old_name}" alterada para "{name}".', 'info')
        
    return redirect(url_for('admin.list_units'))

@admin_bp.route('/settings/units/toggle/<uuid:unit_id>', methods=['POST'])
def toggle_unit(unit_id):
    unit = Unit.query.get_or_404(unit_id)
    unit.is_active = not unit.is_active
    db.session.commit()
    status = "ativada" if unit.is_active else "arquivada"
    flash(f'Unidade {unit.name} foi {status}.', 'info')
    return redirect(url_for('admin.list_units'))

@admin_bp.route('/settings/units/delete/<uuid:unit_id>', methods=['POST'])
def delete_unit(unit_id):
    from models import Vehicle, Reservation
    unit = Unit.query.get_or_404(unit_id)
    
    # Verificação de dependências
    has_users = User.query.filter_by(unit_id=unit_id).first()
    has_vehicles = Vehicle.query.filter_by(unit_id=unit_id).first()
    has_reservations = Reservation.query.filter_by(unit_id=unit_id).first()
    
    if has_users or has_vehicles or has_reservations:
        reasons = []
        if has_users: reasons.append("usuários")
        if has_vehicles: reasons.append("veículos")
        if has_reservations: reasons.append("reservas")
        flash(f'Não é possível excluir a unidade "{unit.name}" permanentemente pois existem {", ".join(reasons)} vinculados. Mantenha-a "Arquivada".', 'danger')
    else:
        db.session.delete(unit)
        db.session.commit()
        flash(f'Unidade "{unit.name}" foi removida definitivamente.', 'success')
        
    return redirect(url_for('admin.list_units'))

@admin_bp.route('/settings/users', methods=['GET'])
def users():
    # Ordenação em memória pois full_name é um campo criptografado (property) e não pode ser ordenado via SQL diretamente
    all_users = User.query.all()
    users_list = sorted(all_users, key=lambda u: u.full_name.lower())
    units_list = Unit.query.filter_by(is_active=True).order_by(Unit.name).all()
    return render_template('admin/tab_users.html', active_tab='users', users=users_list, units=units_list)

@admin_bp.route('/settings/users/action', methods=['POST'])
def users_action():
    action = request.form.get('action')
    user_id = request.form.get('user_id')
    
    if action == 'create_user':
        email = request.form.get('email').lower()
        full_name = request.form.get('full_name')
        username = request.form.get('username') or None
        role = request.form.get('role', UserRole.USER_L1)
        unit_id = request.form.get('unit_id') if request.form.get('unit_id') != 'None' else None
        
        # Verificar se email ja existe, incluindo soft-deleted
        existing = User.query.filter_by(email=email).first()
        if existing:
            if getattr(existing, 'account_status', '') == AccountStatus.DELETED:
                # Recadastro reabilita a conta
                existing.full_name = full_name
                existing.username = username
                existing.role = role
                existing.unit_id = unit_id
                existing.account_status = AccountStatus.ACTIVE
                db.session.commit()
                flash(f'O usuário com e-mail {email} estava deletado e foi Restaurado!', 'success')
            else:
                flash(f'Erro: O e-mail {email} já está em uso no sistema ativo.', 'danger')
            return redirect(url_for('admin.users'))
            
        new_user = User(
            email=email,
            username=username,
            role=role,
            unit_id=unit_id,
            account_status=AccountStatus.ACTIVE
        )
        new_user.full_name = full_name # Usa o setter (cryptografia)
        db.session.add(new_user)
        db.session.commit()
        flash(f'Novo Usuário {full_name} cadastrado com sucesso!', 'success')
        return redirect(url_for('admin.users'))

    # Para demais ações, localizar o usuário
    user = User.query.get_or_404(user_id)
    
    # Proteção L3: Não pode editar ADMIN
    my_role = session.get('user_role')
    if my_role == UserRole.LOCAL_MGR_L3 and user.role in [UserRole.ADMIN_L5, UserRole.AUDITOR_L4]:
        flash('Você não tem permissão de nível para modificar Administradores ou Auditores globais.', 'danger')
        return redirect(url_for('admin.users'))
        
    if action == 'edit_user':
        user.full_name = request.form.get('full_name')
        user.email = request.form.get('email')
        user.username = request.form.get('username') or None
        user.role = request.form.get('role')
        unit_id = request.form.get('unit_id')
        user.unit_id = unit_id if unit_id != 'None' else None
        db.session.commit()
        flash(f'Perfil de {user.full_name} salvo.', 'success')
        
    elif action == 'promote_l3':
        user.role = UserRole.LOCAL_MGR_L3
        db.session.commit()
        flash(f'{user.full_name} foi promovido ao painel de Facilities (L3).', 'info')
        
    elif action == 'demote_l1':
        user.role = UserRole.USER_L1
        db.session.commit()
        flash(f'{user.full_name} foi rebaixado aos privilégios de Usuário Comum (L1).', 'info')
        
    elif action == 'block_account':
        user.account_status = AccountStatus.BLOCKED
        db.session.commit()
        flash(f'O Acesso de logon da conta de {user.full_name} foi bloqueado.', 'warning')
        
    elif action == 'unblock_account':
        user.account_status = AccountStatus.ACTIVE
        db.session.commit()
        flash(f'Conta de {user.full_name} foi reestabelecida.', 'success')
        
    elif action == 'revoke_driver':
        user.driver_status = DriverStatus.BLOCKED
        db.session.commit()
        flash(f'Acesso do motorista CNH revogado temporariamente.', 'danger')
        
    elif action == 'approve_driver':
        user.driver_status = DriverStatus.APPROVED
        db.session.commit()
        flash(f'Status do motorista reativado para aprovado.', 'success')

    elif action == 'delete_account':
        user.account_status = AccountStatus.DELETED
        db.session.commit()
        flash(f'Conta de {user.full_name} Deletada (Soft Delete oculto).', 'danger')
        
    elif action == 'restore_account':
        user.account_status = AccountStatus.ACTIVE
        db.session.commit()
        flash(f'Conta de {user.full_name} reabilitada do Delete Histórico.', 'success')

    return redirect(url_for('admin.users'))
