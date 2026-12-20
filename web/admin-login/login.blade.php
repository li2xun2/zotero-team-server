<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="csrf-token" content="{{ csrf_token() }}">
    <meta name="color-scheme" content="light">
    <title>Sign in - ZotPrime Admin</title>
    <link rel="stylesheet" href="/css/admin-login.css">
</head>
<body class="admin-auth-body">
<main class="admin-auth-shell">
    <section class="admin-brand-panel" aria-label="About ZotPrime Admin">
        <div class="admin-brand-top">
            <div class="admin-brand-mark" aria-hidden="true">
                <svg viewBox="0 0 64 64" role="img">
                    <path d="M10 16c8-4 15-4 22 0v34c-7-4-14-4-22 0V16Z"/>
                    <path d="M54 16c-8-4-15-4-22 0v34c7-4 14-4 22 0V16Z"/>
                    <path d="M21 25h11M21 33h11M32 25h11M32 33h11"/>
                </svg>
            </div>
            <div>
                <p class="admin-eyebrow">Research Operations</p>
                <h1>ZotPrime Admin</h1>
            </div>
        </div>

        <div class="admin-brand-copy">
            <p class="admin-lede">Accounts. Roles.<br>Research that stays<br>accountable.</p>
            <ul class="admin-feature-list">
                <li>Create and manage Zotero accounts</li>
                <li>Assign admin and member group roles</li>
                <li>Keep administration on the server</li>
            </ul>
        </div>

        <p class="admin-brand-footer">Server-side control plane · 2FA protected</p>
    </section>

    <section class="admin-form-panel">
        <div class="admin-form-card">
            <p class="admin-kicker">Administrator access</p>
            <h2>Sign in to the console</h2>
            <p class="admin-sub">Manage team accounts, groups and permissions.</p>

            @if ($errors->any())
                <div class="admin-error" role="alert">
                    <ul>
                        @foreach ($errors->all() as $error)
                            <li>{{ $error }}</li>
                        @endforeach
                    </ul>
                </div>
            @endif

            <form id="admin-login-form" method="POST" action="{{ route('login') }}">
                @csrf
                <input type="text" name="website" style="display:none" tabindex="-1" autocomplete="off">

                <label for="username">Username</label>
                <div class="admin-input-wrap">
                    <input id="username" name="username" type="text" value="{{ old('username') }}" required autofocus autocomplete="username">
                </div>

                <div class="admin-label-row">
                    <label for="password">Password</label>
                    <span class="admin-hint">Case-sensitive</span>
                </div>
                <div class="admin-input-wrap">
                    <input id="password" name="password" type="password" required autocomplete="current-password">
                    <button id="password-toggle" class="admin-password-toggle" type="button" aria-label="Show password">Show</button>
                </div>

                <button class="admin-submit" type="submit">
                    <span>Sign in</span>
                    <span aria-hidden="true">→</span>
                </button>
            </form>

            <p class="admin-support">Authorized administrators only. Access requires a 6-digit verification code.</p>
        </div>
    </section>
</main>

<script>
    (function () {
        const toggle = document.getElementById("password-toggle");
        const input = document.getElementById("password");
        if (!toggle || !input) return;
        toggle.addEventListener("click", function () {
            const hidden = input.type === "password";
            input.type = hidden ? "text" : "password";
            toggle.textContent = hidden ? "Hide" : "Show";
            toggle.setAttribute("aria-label", hidden ? "Hide password" : "Show password");
            input.focus();
        });
    })();
</script>
</body>
</html>
