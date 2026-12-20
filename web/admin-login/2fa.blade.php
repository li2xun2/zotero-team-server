<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="csrf-token" content="{{ csrf_token() }}">
    <meta name="color-scheme" content="light">
    <title>Two-factor verification - ZotPrime Admin</title>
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
            <p class="admin-lede">One more step.<br>Keep the control plane<br>protected.</p>
            <ul class="admin-feature-list">
                <li>Accounts and roles are server-side</li>
                <li>Admin access is protected by 2FA</li>
                <li>Normal users only sign in from Zotero</li>
            </ul>
        </div>

        <p class="admin-brand-footer">Server-side control plane · 2FA protected</p>
    </section>

    <section class="admin-form-panel">
        <div class="admin-form-card admin-2fa-card">
            <p class="admin-kicker">Administrator access</p>
            <h2>Two-factor verification</h2>
            <p class="admin-sub">Enter the 6-digit code from your authenticator app.</p>

            @if ($errors->any())
                <div class="admin-error" role="alert">
                    <ul>
                        @foreach ($errors->all() as $error)
                            <li>{{ $error }}</li>
                        @endforeach
                    </ul>
                </div>
            @endif

            @if ($qrCodeUrl)
                <div class="admin-qr-wrap">
                    <img src="{{ $qrCodeUrl }}" alt="Authenticator setup QR code" class="admin-qr">
                    <p class="admin-qr-caption">Scan this QR code with Google Authenticator.</p>
                    <p class="admin-secret-label">Or enter this secret manually:</p>
                    <code class="admin-secret">{{ $secret }}</code>
                </div>
            @endif

            <form method="POST" action="{{ route('2fa') }}">
                @csrf
                <label for="code">6-digit code</label>
                <div class="admin-input-wrap">
                    <input id="code" name="code" type="text" inputmode="numeric" pattern="[0-9]{6}" maxlength="6" required autofocus autocomplete="one-time-code" class="admin-code-input">
                </div>

                <button class="admin-submit" type="submit">
                    <span>Verify</span>
                    <span aria-hidden="true">→</span>
                </button>
            </form>

            <p class="admin-support">Only server administrators can enter this console.</p>
        </div>
    </section>
</main>
</body>
</html>
