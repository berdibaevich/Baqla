import re
import json
from django.db import transaction, IntegrityError
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import login
from django.http import JsonResponse

from src.utils import (
    parse_init_data,
    PARENT_PLACEHOLDERS_KAA,
    webapp_access,
    Status,
    Role,
    InviteType
)

from src.apps.academy.models import Student, Invite
from src.integrations import github_service, GitHubError
from src.apps.academy.notifications import notify_mentor_new_student

from .forms import StudentRegisterForm
from .services import (
    get_or_create_user, 
    get_redirect_url,
    get_parent_invite,
    build_share_url
)

GH_USERNAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")


@csrf_exempt
def webapp_auth(request):

    if request.method != "POST":
        return JsonResponse({"error": "Failed: Method not allowed."}, status=405)

    if request.user.is_authenticated and request.user.is_active:
        return JsonResponse({'redirect': get_redirect_url(request.user)})

    try:
        body = json.loads(request.body)
        init_data = body.get("initData", "")
    except Exception:
        return JsonResponse({"error": "Failed: Invalid body."}, status=400)
 
    tg_user = parse_init_data(init_data)
    
    if not tg_user:
        return JsonResponse(
            {"error": "Failed: Authorization problem. Please open again the WebApp."}
        )

    user, is_new = get_or_create_user(tg_user)

    if not user.is_active:
        return JsonResponse({"error": "blocked"}, status=403)

    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return JsonResponse({"redirect": get_redirect_url(user)})


@webapp_access(statuses=[Status.NEW])
def register_page(request):

    if request.method == "POST":
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            user = request.user
            try:
                with transaction.atomic():
                    user.full_name = data['full_name']
                    user.role = Role.STUDENT
                    user.status = Status.PENDING
                    user.save(update_fields=["full_name", "role", "status"])

                    student = Student.objects.create(
                        user = user,
                        group = data['group'],
                        github_username = data['github_username']
                    )

                    Invite.objects.create(
                        type=InviteType.PARENT,
                        created_by=user,
                        payload={
                            "relationship_type": data["relationship"],
                            "parent_name": data["parent_name"],
                            "parent_phone": data["parent_phone"]
                        } 
                    )

                    transaction.on_commit(
                        lambda: notify_mentor_new_student(student=student, data=data)
                    )


            except IntegrityError:
                form.add_error("github_username", StudentRegisterForm.ERR_GITHUB_TAKEN)
            else:
                return redirect("pending")
    else:
        form = StudentRegisterForm()

    ctx = {
        "form": form,
        "parent_placeholders": {str(k): v for k, v in PARENT_PLACEHOLDERS_KAA.items()}
    }
    return render(request, 'auth/register.html', ctx)


@webapp_access(statuses=[Status.PENDING])
def pending_page(request):
    invite = get_parent_invite(request.user)
    connected = bool(invite and invite.used_at)

    return render(request, 'auth/pending.html', {
        "parent_connected": connected,
        "invite_expired": bool(invite and not connected and not invite.is_valid),
        "share_url": build_share_url(invite) if invite and invite.is_valid else None
    })


@webapp_access(statuses=[Status.REJECTED])
def rejected_page(request):
    return render(request, 'auth/rejected.html')


async def check_github(request):
    username = request.GET.get("username", "").strip()

    return JsonResponse({'exists': True}) # Keyin alip taslaymiz!!!

    if not GH_USERNAME_RE.match(username):
        return JsonResponse({"exists": False, "error": "invalid"})

    try:
        exists = await github_service.check_user_exists(username)
    except GitHubError:
        return JsonResponse({"exists": False, "error": "unavailable"}, status=502)

    return JsonResponse({'exists': exists})