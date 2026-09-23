from django.shortcuts import render
from django.http import JsonResponse
import pandas as pd


def index(request):
    return render(request, 'index.html')


def upload(request):
    if request.method == "POST" and request.FILES.get('file'):

        file = request.FILES['file']
        df = pd.read_csv(file)

        # Data Cleaning
        df = df.dropna()
        df = df.drop_duplicates()

        # Save in session
        request.session['data'] = df.to_json()

        return JsonResponse({
            "columns": df.columns.tolist(),
            "data": df.head(10).to_dict()
        })

    return JsonResponse({"error": "No file uploaded"})


def get_df(request):
    if 'data' not in request.session:
        return None
    return pd.read_json(request.session['data'])


def chart_data(request):
    df = get_df(request)
    if df is None:
        return JsonResponse({"error": "Upload file first"})

    col = request.GET.get("col")

    if col not in df.columns:
        return JsonResponse({"error": "Invalid column"})

    labels = df[df.columns[0]].astype(str).tolist()
    values = df[col].tolist()

    return JsonResponse({
        "labels": labels,
        "values": values
    })


def insights(request):
    df = get_df(request)
    if df is None:
        return JsonResponse({"error": "Upload file first"})

    col = request.GET.get("col")

    if col not in df.columns:
        return JsonResponse({"error": "Invalid column"})

    max_val = df[col].max()
    min_val = df[col].min()
    avg = df[col].mean()

    trend = "increasing" if df[col].iloc[-1] > df[col].iloc[0] else "decreasing"

    insight = f"""
📊 Average: {avg:.2f}
📈 Highest: {max_val}
📉 Lowest: {min_val}
📊 Trend: {trend}
"""

    return JsonResponse({"insight": insight})


def ask(request):
    df = get_df(request)
    if df is None:
        return JsonResponse({"ans": "Upload file first"})

    q = request.GET.get("q").lower()
    col = request.GET.get("col")

    if col not in df.columns:
        return JsonResponse({"ans": "Invalid column"})

    if "highest" in q:
        return JsonResponse({"ans": f"Highest value is {df[col].max()}"})

    elif "lowest" in q:
        return JsonResponse({"ans": f"Lowest value is {df[col].min()}"})

    elif "average" in q:
        return JsonResponse({"ans": f"Average is {df[col].mean():.2f}"})

    elif "trend" in q:
        trend = "increasing" if df[col].iloc[-1] > df[col].iloc[0] else "decreasing"
        return JsonResponse({"ans": f"Trend is {trend}"})

    else:
        return JsonResponse({
            "ans": "Try: highest, lowest, average, trend"
        })
    


from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User


from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User


def auth_page(request):

    if request.method == "POST":

        action = request.POST.get('action')

        # 🔐 LOGIN
        if action == "login":
            username = request.POST.get('username', '').strip()
            password = request.POST.get('password', '').strip()

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                return render(request, 'auth.html', {
                    'error': 'Invalid login',
                    'mode': 'login'
                })

        # 🆕 SIGNUP (YOUR CODE GOES HERE)
        elif action == "signup":

            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            email = request.POST.get('email', '').strip()
            password = request.POST.get('password', '').strip()

            if not email or not password:
                return render(request, 'auth.html', {
                    'error': 'Email and password required',
                    'mode': 'signup'
                })

            username = email  # email used as username

            if User.objects.filter(username=username).exists():
                return render(request, 'auth.html', {
                    'error': 'User already exists',
                    'mode': 'signup'
                })

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            return render(request, 'auth.html', {
                'success': 'Account created successfully!',
                'mode': 'login'
            })

    return render(request, 'auth.html')
# HOME
def home(request):
    return render(request, 'home.html')


def upload_page(request):
    return render(request, 'upload.html')


def dashboard(request):
    return render(request, 'dashboard.html')


def logout_user(request):
    logout(request)
    return redirect('/index')


import pandas as pd

def read_dataset(path):
    df = pd.read_csv(path)
    return df


def upload_csv(request):
    if request.method == "POST":
        file = request.FILES["file"]
        dataset = Dataset.objects.create(name=file.name, file=file)

        return redirect("dashboard")
    

from django.shortcuts import render
from .models import Dataset
import pandas as pd

def dashboard(request):
    dataset = Dataset.objects.last()

    if dataset:
        df = pd.read_csv(dataset.file.path)

        context = {
            "columns": df.columns.tolist(),
            "data": df.head(20).to_html(),
            "rows": len(df),
            "mean": df.select_dtypes("number").mean().to_dict(),
            "max": df.select_dtypes("number").max().to_dict(),
        }
    else:
        context = {
            "columns": [],
            "data": "",
            "rows": 0,
            "mean": {},
            "max": {},
        }

    return render(request, "dashboard.html", context)


import pandas as pd
from django.http import JsonResponse
from .models import Dataset

def analyze(request, id):
    obj = DataFile.objects.get(id=id)
    df = pd.read_csv(obj.file.path)

    numeric_cols = df.select_dtypes(include='number').columns.tolist()

    kpi = {
        "rows": len(df),
        "columns": len(df.columns),
        "mean": float(df[numeric_cols[0]].mean()) if numeric_cols else 0
    }

    return JsonResponse({
        "columns": df.columns.tolist(),
        "numeric": numeric_cols,
        "kpi": kpi,
        "data": df.head(50).to_dict(orient="records")
    })


def filter_data(request):
    id = request.GET.get("id")
    col = request.GET.get("column")
    agg = request.GET.get("agg", "sum")

    obj = DataFile.objects.get(id=id)
    df = pd.read_csv(obj.file.path)

    if agg == "sum":
        result = df.groupby(col).sum(numeric_only=True)
    elif agg == "mean":
        result = df.groupby(col).mean(numeric_only=True)
    else:
        result = df[col].value_counts()

    return JsonResponse({
        "labels": result.index.tolist(),
        "values": result.iloc[:,0].tolist() if hasattr(result, 'iloc') else result.tolist()
    })

from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import Dataset
import pandas as pd


def dashboard(request):
    datasets = Dataset.objects.all().order_by('-id')
    return render(request, "dashboard.html", {"datasets": datasets})


def upload_dataset(request):
    if request.method == "POST":
        file = request.FILES.get("file")

        if file:
            Dataset.objects.create(name=file.name, file=file)

    return redirect("dashboard")


def analyze_dataset(request, id):
    obj = Dataset.objects.get(id=id)
    df = pd.read_csv(obj.file.path)

    numeric = df.select_dtypes(include="number").columns.tolist()

    return JsonResponse({
        "columns": df.columns.tolist(),
        "numeric": numeric,
        "rows": len(df),
    })


def filter_data(request):
    id = request.GET.get("id")
    col = request.GET.get("column")
    agg = request.GET.get("agg", "sum")

    obj = Dataset.objects.get(id=id)
    df = pd.read_csv(obj.file.path)

    if agg == "sum":
        result = df.groupby(col).sum(numeric_only=True)
    elif agg == "mean":
        result = df.groupby(col).mean(numeric_only=True)
    else:
        result = df[col].value_counts()

    return JsonResponse({
        "labels": result.index.tolist(),
        "values": result.iloc[:, 0].tolist() if hasattr(result, 'iloc') else result.tolist()
    })


def download_csv(request, id):
    obj = Dataset.objects.get(id=id)
    return redirect(obj.file.url)


def ai_query(request):
    id = request.GET.get("id")
    q = request.GET.get("query", "").lower()

    obj = Dataset.objects.get(id=id)
    df = pd.read_csv(obj.file.path)

    if "max" in q:
        return JsonResponse({"result": df.max(numeric_only=True).to_dict()})
    elif "min" in q:
        return JsonResponse({"result": df.min(numeric_only=True).to_dict()})
    elif "average" in q:
        return JsonResponse({"result": df.mean(numeric_only=True).to_dict()})

    return JsonResponse({"result": "Try: max, min, average"})


def dashboard(request):
    return render(request, 'dashboard.html')

def datasets(request):
    return render(request, 'datasets.html')

def ai_insights_page(request):
    return render(request, 'ai_insights.html')

def ai_insights_page(request):
    dataset = Dataset.objects.last()  # or your model
    data = []

    if dataset:
        import pandas as pd
        df = pd.read_csv(dataset.file.path)
        data = df.to_dict(orient='records')

    return render(request, 'ai_insights.html', {
        'data': data
    })

from django.shortcuts import redirect

def index(request):
    return redirect('/dashboard/')



from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import pandas as pd
import json


def dashboard(request):
    return render(request, 'dashboard.html')


@csrf_exempt
def upload_dataset(request):
     # CLEAN DATA
            df = df.fillna('')

            # DATA PREVIEW
            preview = df.head(10).to_dict(orient='records')

            # KPI
            rows = len(df)
            cols = len(df.columns)

            numeric_cols = df.select_dtypes(include='number')

            max_value = 0
            avg_value = 0

            if not numeric_cols.empty:
                max_value = numeric_cols.max().max()
                avg_value = round(numeric_cols.mean().mean(), 2)
                 # AI INSIGHT
            insight = "Not enough structured data"

            try:
                text_col = df.select_dtypes(include='object').columns[0]
                num_col = numeric_cols.columns[0]

                grouped = df.groupby(text_col)[num_col].sum().sort_values(ascending=False)

                top_label = grouped.index[0]
                top_value = grouped.iloc[0]
                total = grouped.sum()

                share = round((top_value / total) * 100, 1)

                insight = f"{top_label} dominates with {share}% contribution."

            except:
                pass

            # CHART DATA
            chart_data = {
                'labels': [],
                'values': []
            }

            try:
                text_col = df.select_dtypes(include='object').columns[0]
                num_col = numeric_cols.columns[0]
                grouped = df.groupby(text_col)[num_col].sum().sort_values(ascending=False)

                chart_data['labels'] = list(grouped.index.astype(str))[:10]
                chart_data['values'] = list(grouped.values)[:10]

            except:
                pass


            import pandas as pd

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


def dashboard(request):
    return render(request, 'dashboard.html')


@csrf_exempt

def upload_csv(request):

    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'error': 'Invalid request method'
        })
    try:

        csv_file = request.FILES.get('file')

        if not csv_file:
            return JsonResponse({
                'success': False,
                'error': 'No file uploaded'
            })

        df = pd.read_csv(csv_file)

        df = df.fillna('')

        rows = df.head(5000).to_dict(orient='records')

        return JsonResponse({
            'success': True,
            'headers': list(df.columns),
            'rows': rows,
            'total_rows': len(df)
        })

    except Exception as e:

        return JsonResponse({
            'success': False,
            'error': str(e)
        })
    
    import pandas as pd
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def upload_csv(request):

    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "error": "POST request required"
        })

    try:
        file = request.FILES['file']

        df = pd.read_csv(file)

        df = df.fillna("")

        rows = df.head(5000).to_dict(orient='records')

        return JsonResponse({
            "success": True,
            "headers": list(df.columns),
            "rows": rows
        })

    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })


from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def profile(request):

    profile = request.user.profile

    return render(request, 'profile.html', {
        'profile': profile
    })

from django.shortcuts import render
from django.contrib.auth.decorators import login_required


from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def upgrade_plan(request):

    return render(request, 'upgrade_plan.html', {
        'profile': request.user.profile
    })


@login_required
def edit_profile(request):
    return render(request, 'edit_profile.html')


@login_required
def saved_dashboards(request):
    return render(request, 'saved_dashboards.html')


from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

@login_required
def activate_pro(request):
    profile = request.user.profile
    profile.premium_plan = 'PRO'
    profile.ai_credits = 1000
    profile.save()
    return redirect('profile')


@login_required
def activate_premium(request):
    profile = request.user.profile
    profile.premium_plan = 'PREMIUM'
    profile.ai_credits = 99999
    profile.save()
    return redirect('profile')


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Profile, Activity


@login_required
def upgrade_plan(request):
    profile = request.user.profile
    return render(request, "upgrade_plan.html", {"profile": profile})


# =========================
# ACTIVATE PRO PLAN
# =========================
@login_required
def activate_pro(request):
    profile = request.user.profile

    profile.premium_plan = "PRO"
    profile.ai_credits += 1000
    profile.save()

    Activity.objects.create(
        user=request.user,
        action="Upgraded to PRO plan"
    )

    return redirect("profile")


# =========================
# ACTIVATE PREMIUM PLAN
# =========================
@login_required
def activate_premium(request):
    profile = request.user.profile

    profile.premium_plan = "PREMIUM"
    profile.ai_credits += 5000
    profile.save()

    Activity.objects.create(
        user=request.user,
        action="Upgraded to PREMIUM plan"
    )

    return redirect("profile")

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Profile, Activity


# 1. Upgrade page (pricing page)
@login_required
def upgrade_plan(request):
    profile = request.user.profile
    return render(request, "upgrade_plan.html", {"profile": profile})


# 2. Checkout page (NO upgrade here)
@login_required
def checkout_pro(request):
    profile = request.user.profile
    return render(request, "checkout_pro.html", {"profile": profile})


# 3. Payment success → ONLY HERE upgrade happens
@login_required
def payment_success_pro(request):
    profile = request.user.profile

    # Upgrade logic AFTER payment verification
    profile.premium_plan = "PRO"
    profile.ai_credits += 1000
    profile.save()

    Activity.objects.create(
        user=request.user,
        action="Upgraded to PRO via payment"
    )

    return redirect("profile")

import razorpay
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Payment, Subscription, Invoice

client = razorpay.Client(auth=("YOUR_KEY", "YOUR_SECRET"))


@login_required
def checkout_pro(request):

    amount = 49900  # ₹499 in paise

    order = client.order.create({
        "amount": amount,
        "currency": "INR",
        "payment_capture": 1
    })

    payment = Payment.objects.create(
        user=request.user,
        razorpay_order_id=order["id"],
        amount=499
    )

    return render(request, "checkout_pro.html", {
        "order_id": order["id"],
        "amount": amount,
        "razorpay_key": "YOUR_KEY"
    })

@login_required
def payment_success(request):

    payment_id = request.GET.get("payment_id")
    order_id = request.GET.get("order_id")

    payment = Payment.objects.get(razorpay_order_id=order_id)

    payment.razorpay_payment_id = payment_id
    payment.status = "SUCCESS"
    payment.save()

    # SUBSCRIPTION UPGRADE
    sub, _ = Subscription.objects.get_or_create(user=request.user)
    sub.plan = "PRO"
    sub.is_active = True
    sub.save()

    # UPDATE PROFILE
    profile = request.user.profile
    profile.premium_plan = "PRO"
    profile.ai_credits += 1000
    profile.save()

    # CREATE INVOICE
    Invoice.objects.create(
        user=request.user,
        plan="PRO",
        amount=499
    )

    return redirect("profile")

from django.conf import settings
import razorpay

client = razorpay.Client(auth=(
    settings.RAZORPAY_KEY_ID,
    settings.RAZORPAY_KEY_SECRET
))


import razorpay
from django.conf import settings
from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def checkout_pro(request):

    client = razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )

    order = client.order.create({
        "amount": 49900,
        "currency": "INR",
        "payment_capture": "1"
    })

    return render(request, 'checkout_pro.html', {
        'order': order,
        'key_id': settings.RAZORPAY_KEY_ID
    })

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def auth_page(request):

    # =========================
    # LOGIN
    # =========================

    if request.method == "POST":

        action = request.POST.get("action")

        # =====================
        # LOGIN SYSTEM
        # =====================

        if action == "login":

            email = request.POST.get("email")
            password = request.POST.get("password")

            try:

                user_obj = User.objects.get(email=email)

                username = user_obj.username

                user = authenticate(
                    request,
                    username=username,
                    password=password
                )

                if user is not None:

                    login(request, user)

                    messages.success(
                        request,
                        "Login successful"
                    )

                    return redirect("dashboard")

                else:

                    return render(request,
                        "auth.html",
                        {
                            "error":"Invalid password",
                            "mode":"login"
                        }
                    )

            except User.DoesNotExist:

                return render(request,
                    "auth.html",
                    {
                        "error":"Account not found",
                        "mode":"login"
                    }
                )

        # =====================
        # SIGNUP SYSTEM
        # =====================

        elif action == "signup":

            first_name = request.POST.get("first_name")
            last_name = request.POST.get("last_name")
            email = request.POST.get("email")
            password = request.POST.get("password")

            # username from email
            username = email.split("@")[0]

            # prevent duplicate username
            base_username = username
            counter = 1

            while User.objects.filter(username=username).exists():

                username = f"{base_username}{counter}"

                counter += 1

            # check email exists
            if User.objects.filter(email=email).exists():

                return render(request,
                    "auth.html",
                    {
                        "error":"Email already exists",
                        "mode":"signup"
                    }
                )

            # create user
            user = User.objects.create_user(

                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name

            )

            user.save()

            # auto login after signup
            login(request, user)

            return render(request,
                "auth.html",
                {
                    "success":"Account created successfully",
                    "mode":"login"
                }
            )

    return render(request, "auth.html")

def logout_view(request):

    logout(request)

    return redirect("auth")


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Profile

@login_required
def edit_profile(request):

    profile = Profile.objects.get(user=request.user)

    if request.method == "POST":

        # USER MODEL
        request.user.username = request.POST.get("username")
        request.user.email = request.POST.get("email")
        request.user.save()

        # PROFILE MODEL
        profile.bio = request.POST.get("bio")
        profile.github = request.POST.get("github")
        profile.linkedin = request.POST.get("linkedin")
        profile.theme = request.POST.get("theme")
        profile.premium_plan = request.POST.get("premium_plan")

        # PROFILE IMAGE
        if request.FILES.get("profile_picture"):
            profile.profile_picture = request.FILES.get("profile_picture")

        # BANNER IMAGE
        if request.FILES.get("banner"):
            profile.banner = request.FILES.get("banner")

        profile.save()

        return redirect("profile")

    context = {
        "profile": profile
    }

    return render(request, "edit_profile.html", context)

@login_required
def profile(request):

    profile = Profile.objects.get(user=request.user)

    context = {
        "profile": profile,
        "dataset_count": 0,
        "dashboard_count": 0,
        "activity_count": 0,
        "usage_percent": (profile.ai_credits / 500) * 100
    }

    return render(request, "profile.html", context)
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Profile

@login_required
def edit_profile(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        # USER MODEL
        request.user.username = request.POST.get('username')
        request.user.email = request.POST.get('email')
        request.user.save()

        # PROFILE MODEL
        profile.bio = request.POST.get('bio')
        profile.github = request.POST.get('github')
        profile.linkedin = request.POST.get('linkedin')
        profile.theme = request.POST.get('theme')
        profile.premium_plan = request.POST.get('premium_plan')

        # PROFILE PICTURE
        if request.FILES.get('profile_picture'):
            profile.profile_picture = request.FILES.get('profile_picture')

        # BANNER
        if request.FILES.get('banner'):
            profile.banner = request.FILES.get('banner')

        profile.save()

        return redirect('profile')

    context = {
        'profile': profile
    }

    return render(
        request,
        'edit_profile.html',
        context
    )
@login_required
def profile(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    dataset_count = Dataset.objects.filter(
        user=request.user
    ).count()

    

    activity_count = Activity.objects.filter(
        user=request.user
    ).count()

    usage_percent = (profile.ai_credits / 500) * 100

    context = {
        'profile': profile,
        'dataset_count': dataset_count,
        'activity_count': activity_count,
        'usage_percent': usage_percent,
    }

    return render(
        request,
        'profile.html',
        context
    )

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

@login_required
def checkout_pro(request):

    context = {
        "dummy_payment": True
    }

    return render(request, "checkout_pro.html", context)

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

@login_required
def activate_pro(request):

    profile = request.user.profile

    profile.premium_plan = "PRO"
    profile.ai_credits = 1000

    profile.save()

    return redirect('profile')

def premium(request):
    return render(request, "premium.html")

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
from .models import Payment


@login_required
@csrf_exempt
def create_payment(request):
    if request.method == "POST":

        data = json.loads(request.body)

        upi = data.get("upi")
        transaction_id = data.get("transaction_id")
        amount = data.get("amount", 499)

        payment = Payment.objects.create(
            user=request.user,
            razorpay_order_id=transaction_id,  # using as reference
            amount=amount,
            status="SUCCESS",  # demo payment (real would be PENDING → SUCCESS)
            payment_method="UPI",
            razorpay_payment_id=transaction_id,
        )

        return JsonResponse({
            "success": True,
            "payment_id": payment.id
        })

    return JsonResponse({"success": False})

import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Payment


@csrf_exempt
def save_payment(request):

    if request.method == "POST":

        data = json.loads(request.body)

        payment = Payment.objects.create(

            user=request.user if request.user.is_authenticated else None,

            plan="PRO",

            amount=499,

            payment_method=data.get("method"),

            upi_id=data.get("upi_id"),

            transaction_id=data.get("transaction_id"),

            razorpay_order_id=data.get("transaction_id"),

            razorpay_payment_id=data.get("transaction_id"),

            status="SUCCESS"
        )

        return JsonResponse({
            "success": True,
            "payment_id": payment.id
        })

    return JsonResponse({
        "success": False
    })

import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required

from .models import Payment, Profile


@login_required
@csrf_exempt
def save_premium_payment(request):

    if request.method == "POST":

        data = json.loads(request.body)

        payment = Payment.objects.create(

            user=request.user,

            plan="PREMIUM",

            amount=999,

            payment_method="UPI",

            upi_id=data.get("upi_id"),

            transaction_id=data.get("transaction_id"),

            razorpay_order_id=data.get("transaction_id"),

            razorpay_payment_id=data.get("transaction_id"),

            status="SUCCESS"
        )

        # UPGRADE PROFILE

        profile = request.user.profile

        profile.premium_plan = "PREMIUM"

        profile.ai_credits = 999999

        profile.save()

        return JsonResponse({
            "success": True
        })

    return JsonResponse({
        "success": False
    })

from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def pro(request):

    return render(
        request,
        "pro.html"
    )