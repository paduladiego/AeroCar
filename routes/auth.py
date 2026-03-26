from flask import Blueprint, request, session, redirect, url_for, flash, render_template, current_app, send_from_directory
import os
import msal
from datetime import datetime

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.before_app_request
def check_profile_completion():
    from models import User
    if 'user_id' in session:
        endpoint = request.endpoint
        # Permite rotas estáticas e rotas de autenticação, evita loop
        if endpoint and not endpoint.startswith('static') and endpoint not in ['auth.profile', 'auth.logout', 'auth.login']:
            user = User.query.get(session['user_id'])
            if user and not user.username:
                flash('Por favor, defina um nome de usuário (identificador corporativo) para acessar as áreas restritas.', 'warning')
                return redirect(url_for('auth.profile'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    from models import User, db, AccountStatus, UserRole
    
    if request.method == 'POST':
        login_input = request.form.get('username')
        password = request.form.get('password')
        
        from utils.security import check_password_hash
        user = User.query.filter((User.username == login_input) | (User.email == login_input)).first()
        
        if user and user.password_hash and check_password_hash(user.password_hash, password):
            # Validação do status da conta
            status = getattr(user, 'account_status', AccountStatus.ACTIVE)
            if status == AccountStatus.DELETED:
                flash('Conta inativada. Utilize a tela de Cadastro ou SSO para reabilitar seu acesso.', 'warning')
                return redirect(url_for('auth.login'))
            if status == AccountStatus.BLOCKED:
                flash('Acesso bloqueado pelo administrador. Contate o suporte.', 'danger')
                return redirect(url_for('auth.login'))

            session['user_id'] = str(user.id)
            session['user_role'] = user.role
            session['user_name'] = user.full_name
            flash(f'Bem-vindo(a) ao AeroCar, {user.full_name}!', 'success')
            
            # Checa se é gestor ou administrador
            is_staff = 'Facilities' in user.role or 'Administrador' in user.role or 'Auditoria' in user.role
            return redirect(url_for('facilities.list_vehicles') if is_staff else url_for('carpool.find_rides'))
        else:
            flash('Credenciais inválidas. Verifique seu usuário e senha.', 'danger')
            
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    from models import User, Unit, db, SystemSetting, UserRole, DriverStatus
    from utils.security import generate_password_hash
    
    units = Unit.query.filter_by(is_active=True).all()
    
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        unit_id = request.form.get('unit_id')
        
        # Validação de E-mail Permitido
        allowed_setting = SystemSetting.query.filter_by(key='allowed_registration_emails').first()
        if allowed_setting and allowed_setting.value:
            allowed_list = allowed_setting.value
            email_domain = email.split('@')[-1] if '@' in email else None
            
            # Checa se o email exato ou o domínio está na lista
            if email not in allowed_list and email_domain not in allowed_list:
                flash(f'O e-mail {email} não possui autorização para se cadastrar neste sistema. Entre em contato com o Admin.', 'danger')
                return redirect(url_for('auth.register'))

        existing_user = User.query.filter((User.email == email) | (User.username == username)).first()
        if existing_user:
            if existing_user.email == email and getattr(existing_user, 'account_status', AccountStatus.ACTIVE) == AccountStatus.DELETED:
                # Reabilitação automática de cadastro soft-deleted
                existing_user.full_name = full_name
                existing_user.username = username
                existing_user.password_hash = generate_password_hash(password)
                existing_user.unit_id = unit_id
                existing_user.role = UserRole.USER_L1
                existing_user.driver_status = DriverStatus.NONE
                existing_user.account_status = AccountStatus.ACTIVE
                db.session.commit()
                flash('Sua conta estava arquivada e foi restaurada com sucesso! Faça login.', 'success')
                return redirect(url_for('auth.login'))
            else:
                flash('Usuário ou e-mail já cadastrado/ativo no sistema.', 'warning')
                return redirect(url_for('auth.register'))

        new_user = User(
            full_name=full_name,
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            unit_id=unit_id,
            role=UserRole.USER_L1,
            driver_status=DriverStatus.NONE
        )
        db.session.add(new_user)
        db.session.commit()
        
        flash('Cadastro realizado com sucesso! Faça login para continuar.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', units=units)

@auth_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    from models import User, db, DriverStatus, UserRole
    from werkzeug.utils import secure_filename
    import os

    user_id = session.get('user_id')
    user = User.query.get(user_id)

    if request.method == 'POST':
        # Nota: full_name e phone já criptografam automaticamente via User model properties
        user.full_name = request.form.get('full_name')
        user.phone = request.form.get('phone')
        
        # Permitir definição do username se estiver vazio (Primeiro login via SSO)
        new_username = request.form.get('username')
        if not user.username and new_username:
            existing = User.query.filter_by(username=new_username).first()
            if existing and existing.id != user.id:
                flash(f'O usuário "{new_username}" já está em uso no sistema.', 'danger')
                return redirect(url_for('auth.profile'))
            user.username = new_username
        
        if request.form.get('request_driver') == '1':
            if user.role in [UserRole.ADMIN_L5, UserRole.AUDITOR_L4]:
                flash('Administradores e Auditores não podem solicitar perfil de motorista.', 'danger')
                return redirect(url_for('auth.profile'))
                
            user.license_number = request.form.get('license_number')
            expiry_str = request.form.get('license_expiry_date')
            if expiry_str:
                user.license_expiry_date = datetime.fromisoformat(expiry_str).date()
            
            # Upload da foto
            file = request.files.get('license_photo')
            if file and file.filename != '':
                filename = secure_filename(f"cnh_{user.username or user.id}_{file.filename}")
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                user.license_photo_uri = filepath
            
            user.driver_status = DriverStatus.PENDING
            flash('Solicitação de motorista enviada com sucesso! Aguarde a aprovação do Facilities.', 'success')
        else:
            flash('Perfil atualizado.', 'success')
            
        db.session.commit()
        return redirect(url_for('auth.profile'))

    # License number agora é automático via propriedade no model
    return render_template('auth/profile.html', user=user)

@auth_bp.route('/documents/<filename>')
def serve_document(filename):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    # Adicionar aqui verificação se o usuário tem permissão de ver o arquivo (Admin ou Dono)
    user_role = session.get('user_role', '')
    if 'Administrador' in user_role or 'Facilities' in user_role:
        return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)
    
    # TODO: Validar se o arquivo pertence ao usuário logado se não for admin
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@auth_bp.route('/change-password', methods=['GET', 'POST'])
def change_password():
    from models import User, db, UserRole
    from utils.security import check_password_hash, generate_password_hash
    
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user = User.query.get(session['user_id'])
    
    # Bloqueia Admin de trocar senha por aqui conforme solicitado
    if user.role == UserRole.ADMIN_L5:
        flash('Administradores não podem alterar a senha por esta interface.', 'warning')
        return redirect(url_for('auth.profile'))

    if request.method == 'POST':
        current_pw = request.form.get('current_password')
        new_pw = request.form.get('new_password')
        confirm_pw = request.form.get('confirm_password')
        
        if not check_password_hash(user.password_hash, current_pw):
            flash('Senha atual incorreta.', 'danger')
        elif new_pw != confirm_pw:
            flash('As novas senhas não coincidem.', 'danger')
        elif len(new_pw) < 8:
            flash('A nova senha deve ter pelo no menos 8 caracteres.', 'warning')
        else:
            user.password_hash = generate_password_hash(new_pw)
            db.session.commit()
            flash('Senha atualizada com sucesso!', 'success')
            return redirect(url_for('auth.profile'))
            
    return render_template('auth/change_password.html')

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    from models import User, UserRole
    from utils.notifications import send_email
    from itsdangerous import URLSafeTimedSerializer
    
    if request.method == 'POST':
        identity = request.form.get('identity')
        user = User.query.filter((User.email == identity) | (User.username == identity)).first()
        
        if user:
            if user.role == UserRole.ADMIN_L5:
                flash('Recuperação de senha não disponível para administradores via e-mail. Contate o suporte técnico.', 'warning')
                return redirect(url_for('auth.forgot_password'))
            
            # Gera Token seguro (expira em 1h)
            s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
            token = s.dumps(user.email, salt='password-reset-salt')
            
            # Link de Reset
            reset_url = url_for('auth.reset_password', token=token, _external=True)
            
            # Envia E-mail
            subject = "AeroCar: Recuperação de Senha"
            body = f"Olá {user.full_name},\n\nRecebemos uma solicitação para redefinir sua senha no AeroCar.\n\nClique no link abaixo para definir uma nova senha (válido por 1 hora):\n{reset_url}\n\nSe você não solicitou isso, ignore este e-mail."
            
            html_body = f"""
            <div style="font-family: sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #e2e8f0; border-radius: 10px;">
                <h2 style="color: #0f172a;">Aero<span style="color: #38bdf8;">Car</span></h2>
                <h3 style="color: #1e293b;">Recuperação de Senha</h3>
                <p>Olá <strong>{user.full_name}</strong>,</p>
                <p>Recebemos uma solicitação para redefinir sua senha no sistema de gestão de frotas AeroCar.</p>
                <p style="margin: 30px 0;">
                    <a href="{reset_url}" style="background-color: #38bdf8; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block;">Redefinir Minha Senha</a>
                </p>
                <p style="font-size: 0.85rem; color: #64748b;">Ou copie e cole o link no seu navegador:<br>{reset_url}</p>
                <hr style="border: 0; border-top: 1px solid #e2e8f0; margin: 20px 0;">
                <p style="font-size: 0.8rem; color: #94a3b8;">Este link expira em 1 hora. Se você não solicitou a redefinição, nenhuma ação é necessária.</p>
            </div>
            """
            
            if send_email(user.email, subject, body, html_body=html_body):
                flash('Instruções de recuperação enviadas para o seu e-mail.', 'success')
            else:
                flash('Erro ao enviar e-mail. Tente novamente mais tarde.', 'danger')
        else:
            # Por segurança, não confirmamos se o e-mail existe
            flash('Se o usuário ou e-mail existir, as instruções foram enviadas.', 'info')
            
        return redirect(url_for('auth.login'))
        
    return render_template('auth/forgot_password.html')

@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    from models import User, db
    from utils.security import generate_password_hash
    from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadTimeSignature
    
    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        # Valida o token e extrai o e-mail (valido por 1 hora)
        email = s.loads(token, salt='password-reset-salt', max_age=3600)
    except (SignatureExpired, BadTimeSignature):
        flash('O link de recuperação expirou ou é inválido.', 'danger')
        return redirect(url_for('auth.forgot_password'))
        
    user = User.query.filter_by(email=email).first()
    if not user:
        flash('Usuário não encontrado.', 'danger')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        new_pw = request.form.get('password')
        confirm_pw = request.form.get('confirm_password')
        
        if new_pw != confirm_pw:
            flash('As senhas não coincidem.', 'danger')
        elif len(new_pw) < 8:
            flash('A senha deve ter pelo menos 8 caracteres.', 'warning')
        else:
            user.password_hash = generate_password_hash(new_pw)
            db.session.commit()
            flash('Senha redefinida com sucesso! Faça login agora.', 'success')
            return redirect(url_for('auth.login'))
            
    return render_template('auth/reset_password.html')

def _build_msal_app():
    return msal.ConfidentialClientApplication(
        os.getenv('AZURE_CLIENT_ID', os.getenv('MS_CLIENT_ID')),
        authority="https://login.microsoftonline.com/" + os.getenv('AZURE_TENANT_ID', os.getenv('MS_TENANT_ID', 'common')),
        client_credential=os.getenv('AZURE_CLIENT_SECRET', os.getenv('MS_CLIENT_SECRET')),
    )

@auth_bp.route('/login/microsoft')
def login_microsoft():
    if os.getenv('ENABLE_SSO', 'false').lower() != 'true':
        flash('SSO não está habilitado neste ambiente.', 'warning')
        return redirect(url_for('auth.login'))
        
    redirect_uri = os.getenv('SSO_REDIRECT_URI')
    if not redirect_uri:
        flash('Configuração SSO inválida: SSO_REDIRECT_URI não definido.', 'danger')
        return redirect(url_for('auth.login'))
        
    session["flow"] = _build_msal_app().initiate_auth_code_flow(
        scopes=["User.Read"],
        redirect_uri=redirect_uri
    )
    return redirect(session["flow"]["auth_uri"])

def handle_sso_callback():
    from models import User, db, UserRole, DriverStatus, AccountStatus
    from flask import request, session, redirect, url_for, flash
    
    try:
        result = _build_msal_app().acquire_token_by_auth_code_flow(
            session.get("flow", {}), request.args)
        if "error" in result:
            flash(f"Falha na autenticação SSO: {result.get('error_description', result.get('error'))}", 'danger')
            return redirect(url_for('auth.login'))
            
        claims = result.get("id_token_claims", {})
        email = claims.get("preferred_username") or claims.get("email")
        name = claims.get("name", "Usuário SSO")
        
        if not email:
            flash('Não foi possível obter seu e-mail da conta Microsoft.', 'danger')
            return redirect(url_for('auth.login'))
            
        # Procura usuário pelo e-mail
        user = User.query.filter_by(email=email).first()
        if user:
            status = getattr(user, 'account_status', AccountStatus.ACTIVE)
            if status == AccountStatus.DELETED:
                user.account_status = AccountStatus.ACTIVE
                user.role = UserRole.USER_L1
                db.session.commit()
                flash('Conta arquivada reabilitada com sucesso pelo SSO corporativo!', 'success')
            elif status == AccountStatus.BLOCKED:
                flash('O Acesso desta conta encontra-se bloqueado.', 'danger')
                return redirect(url_for('auth.login'))
        else:
            # Primeiro login via SSO - Criar cadastro temporário
            user = User(
                full_name=name,
                username=None,  # Mantém como None para forçar a tela de profile e evitar UniqueViolation
                email=email,
                role=UserRole.USER_L1,
                driver_status=DriverStatus.NONE,
                password_hash=None
            )
            db.session.add(user)
            db.session.commit()
            flash('Cadastro inicial criado! Por favor, defina seu usuário corporativo para finalizar o registro.', 'info')
            
        # Efetua Login
        session['user_id'] = str(user.id)
        session['user_role'] = user.role
        session['user_name'] = user.full_name
        
        if not user.username:
            return redirect(url_for('auth.profile'))
            
        flash(f'Bem-vindo(a) via SSO, {user.full_name}!', 'success')
        is_staff = 'Facilities' in user.role or 'Administrador' in user.role or 'Auditoria' in user.role
        return redirect(url_for('facilities.list_vehicles') if is_staff else url_for('carpool.find_rides'))
        
    except ValueError:
        flash("Sessão de autenticação inválida ou expirada. Tente novamente.", 'warning')
        
    return redirect(url_for('auth.login'))

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Logout realizado com sucesso.', 'info')
    return redirect(url_for('auth.login'))
