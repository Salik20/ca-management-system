import os
from werkzeug.utils import secure_filename
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    abort
)
from config import Config
from werkzeug.security import generate_password_hash
from models import (
    db,
    User,
    Client,
    Task,
    Workflow,
    Document
)
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

app = Flask(__name__)
UPLOAD_FOLDER = "static/uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required():

    if current_user.role != "superadmin":
        abort(403)

with app.app_context():
    db.create_all()

@app.route("/")
def home():

    admin_exists = User.query.filter_by(
        role="superadmin"
    ).first()

    if not admin_exists:
        return redirect("/register")

    return redirect("/login")

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    # Check if SuperAdmin already exists
    existing_admin = User.query.filter_by(
        role="superadmin"
    ).first()

    if existing_admin:
        return redirect("/login")

    if request.method == "POST":

        admin = User(
        
            name=request.form["name"],

            email=request.form["email"],

            password=generate_password_hash(
                request.form["password"]
            ),

            role="superadmin",

            must_change_password=False
        )

        db.session.add(admin)
        db.session.commit()

        return redirect("/login")

    return render_template(
        "register.html"
    )

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(
            email=email
        ).first()

        if user and check_password_hash(
            user.password,
            password
        ):
        
            login_user(user)
        
            if user.must_change_password:
                return redirect("/change-password")
        
            if user.role == "superadmin":
                return redirect("/dashboard")
        
            return redirect("/employee-tasks")
        
        return "Invalid Credentials"

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect("/login")

@app.route("/dashboard")
@login_required
def dashboard():

    admin_required()

    employees = User.query.filter_by(
        role="employee"
    ).count()

    clients = Client.query.count()

    tasks = Task.query.count()

    pending = Task.query.filter_by(
        status="Pending"
    ).count()

    recent_tasks = Task.query.order_by(
    Task.id.desc()
    ).limit(5).all()

    return render_template(
        "dashboard.html",
        employees=employees,
        clients=clients,
        tasks=tasks,
        pending=pending,
        recent_tasks=recent_tasks
    )

@app.route(
    "/employees",
    methods=["GET","POST"]
)
@login_required
def employees():

    admin_required()

    if request.method == "POST":

        employee = User(
        
            name=request.form["name"],

            email=request.form["email"],

            password=generate_password_hash(
                request.form["password"]
            ),

            role="employee",

            must_change_password=True
        )

        db.session.add(employee)

        db.session.commit()

        return redirect("/employees")

    employees = User.query.filter_by(
        role="employee"
    ).all()

    return render_template(
        "employees.html",
        employees=employees
    )
@app.route(
    "/clients",
    methods=["GET","POST"]
)
@login_required
def clients():

    admin_required()

    if request.method == "POST":

        client = Client(

            client_name=request.form[
                "client_name"
            ],

            company_name=request.form[
                "company_name"
            ],

            phone=request.form[
                "phone"
            ],

            email=request.form[
                "email"
            ]
        )

        db.session.add(client)

        db.session.commit()

        return redirect("/clients")

    clients = Client.query.all()

    return render_template(
        "clients.html",
        clients=clients
    )

@app.route(
    "/workflows",
    methods=["GET","POST"]
)
@login_required
def workflows():

    admin_required()

    if request.method == "POST":

        workflow = Workflow(

            workflow_name=request.form[
                "workflow_name"
            ],

            description=request.form[
                "description"
            ]
        )

        db.session.add(workflow)

        db.session.commit()

        return redirect("/workflows")

    workflows = Workflow.query.all()

    return render_template(
        "workflows.html",
        workflows=workflows
    )

@app.route(
    "/tasks",
    methods=["GET","POST"]
)
@login_required
def tasks():

    admin_required()

    if request.method == "POST":

        workflow = Workflow.query.get(
            request.form["workflow_id"]
        )

        task = Task(

            title=workflow.workflow_name,

            employee_id=request.form[
                "employee_id"
            ],

            client_id=request.form[
                "client_id"
            ],

            workflow_id=request.form[
                "workflow_id"
            ],

            status="Pending"
        )

        db.session.add(task)

        db.session.commit()

        return redirect("/tasks")

    employees = User.query.filter_by(
        role="employee"
    ).all()

    clients = Client.query.all()

    workflows = Workflow.query.all()

    tasks = Task.query.all()

    return render_template(
        "tasks.html",

        employees=employees,

        clients=clients,

        workflows=workflows,

        tasks=tasks
    )

@app.route("/employee-tasks")
@login_required
def employee_tasks():

    if current_user.role != "employee":
        return redirect("/dashboard")

    tasks = Task.query.filter_by(
        employee_id=current_user.id
    ).all()

    return render_template(
        "employee_tasks.html",
        tasks=tasks
    )

@app.route(
    "/update-task/<int:task_id>",
    methods=["POST"]
)
@login_required
def update_task(task_id):

    task = Task.query.get(task_id)

    task.status = request.form[
        "status"
    ]

    task.remarks = request.form[
        "remarks"
    ]

    db.session.commit()

    return redirect(
        "/employee-tasks"
    )

@app.route(
    "/documents",
    methods=["GET","POST"]
)
@login_required
def documents():

    if request.method == "POST":

        file = request.files["file"]

        client_id = request.form["client_id"]

        filename = secure_filename(
            file.filename
        )

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )

        file.save(filepath)

        document = Document(

            file_name=filename,

            file_path=filepath,

            client_id=client_id,

            uploaded_by=current_user.id
        )

        db.session.add(document)

        db.session.commit()

        return redirect("/documents")

    clients = Client.query.all()

    docs = Document.query.all()

    return render_template(
        "documents.html",
        docs=docs,
        clients=clients
    )

@app.route(
    "/change-password",
    methods=["GET","POST"]
)
@login_required
def change_password():

    if request.method == "POST":

        old_password = request.form[
            "old_password"
        ]

        new_password = request.form[
            "new_password"
        ]

        confirm_password = request.form[
            "confirm_password"
        ]

        if not check_password_hash(
            current_user.password,
            old_password
        ):
            return "Current password incorrect"

        if new_password != confirm_password:
            return "Passwords do not match"

        current_user.password = (
            generate_password_hash(
                new_password
            )
        )

        current_user.must_change_password = False

        db.session.commit()

        if current_user.role == "superadmin":
            return redirect("/dashboard")

        return redirect("/employee-tasks")

    return render_template(
        "change_password.html"
    )

if __name__ == "__main__":
    app.run(debug=True)