# Flask URL QR Code Generator Design

## Goal

Build a small Flask web application that accepts a complete HTTP or HTTPS URL, generates a QR code on the server, and displays it on the same page.

## Scope

The first version includes:

- A single responsive web page with a URL input and submit button.
- Server-side validation that accepts only URLs with an `http` or `https` scheme and a non-empty network location.
- Server-side PNG QR code generation.
- An inline QR code result and the submitted URL.
- Clear Chinese error messages for invalid input or generation failure.

The first version does not include downloads, generation history, URL copying, user accounts, persistence, or a reusable public QR image API.

## Architecture

`app.py` owns the Flask application, request handling, URL validation, and in-memory QR code generation. `templates/index.html` owns the page structure and presentation. A small stylesheet may be embedded in the template because there is only one page and no shared visual system.

The application uses Flask, `qrcode`, and Pillow. Dependencies are pinned at compatible versions in `requirements.txt` and documented in a short README.

## Request and Data Flow

1. A GET request to `/` renders the empty form.
2. The user submits the form to `/` with POST.
3. Flask trims the submitted value and parses it with Python's URL parsing utilities.
4. Validation succeeds only when the normalized scheme is exactly `http` or `https` and the parsed URL has a hostname.
5. The application generates a PNG QR code into an in-memory byte buffer.
6. The PNG is Base64-encoded and passed to the template as a `data:image/png;base64,...` source.
7. The template displays the QR code and the original trimmed URL. No image or request history is written to disk.

## Interface

The page has a centered card containing:

- A Chinese title and short instruction.
- A URL input with an example placeholder.
- A primary button labelled `產生 QR Code`.
- An inline error message area.
- A result area containing the generated QR image and submitted URL.

The layout remains usable on narrow mobile screens. The URL value remains in the input after submission so users can correct invalid input without retyping it.

## Validation and Error Handling

Empty input returns a specific prompt asking for a URL. Inputs without an HTTP(S) scheme, inputs using another scheme, and inputs without a hostname return a validation error on the same page. The application does not automatically add a scheme or convert arbitrary text.

Unexpected QR generation errors are caught at the request boundary, logged by Flask, and shown to the user as a generic Chinese error without exposing an internal stack trace. Jinja's default HTML escaping remains enabled for all submitted values.

There are no external URL requests: the URL is encoded as text, so the server does not visit user-supplied destinations.

## Testing

Pytest tests use Flask's test client and cover:

- GET `/` returns the form successfully.
- Valid HTTP and HTTPS URLs return a page containing a PNG data URI.
- Empty input is rejected.
- Missing schemes, unsupported schemes, and missing hostnames are rejected.
- Submitted HTML is escaped rather than rendered as markup.

Manual verification checks the page at desktop and mobile widths and scans one generated QR code with a phone or QR reader to confirm it contains the submitted URL.

## Running and Deployment Boundary

The README documents virtual-environment creation, dependency installation, and local startup. Flask's built-in development server is appropriate for this local example. Production deployment configuration is outside this version's scope.

## Acceptance Criteria

- A user can open the home page, submit a valid HTTP(S) URL, and see its QR code without a page error.
- Invalid input produces a clear Chinese message and no QR code.
- QR images and submitted URLs are not persisted.
- Automated tests for the validation and rendering paths pass.
