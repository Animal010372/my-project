from flask import Flask, request, redirect, url_for, render_template_string, session

app = Flask(__name__)
app.secret_key = "secret123"

# Fake database (for demo)
users = {
    "VOTER001": {"aadhaar": "123456789012", "fingerprint": "1111", "voted": False},
    "VOTER002": {"aadhaar": "987654321098", "fingerprint": "2222", "voted": False}
}

votes = {
    "Candidate A": 0,
    "Candidate B": 0,
    "Candidate C": 0
}

# ---------------- LOGIN PAGE ----------------
login_html = """
<h2>Login</h2>
<form method="POST">
    Voter ID: <input type="text" name="voter_id"><br><br>
    Aadhaar No: <input type="text" name="aadhaar"><br><br>
    Fingerprint (PIN): <input type="password" name="fingerprint"><br><br>
    <button type="submit">Login</button>
</form>
<p style="color:red;">{{ error }}</p>
"""

# ---------------- VOTING PAGE ----------------
vote_html = """
<h2>Vote</h2>
<form method="POST">
    {% for option in options %}
        <input type="radio" name="option" value="{{ option }}" required> {{ option }}<br>
    {% endfor %}
    <br>
    <button type="submit">Submit Vote</button>
</form>
"""

# ---------------- RESULT PAGE ----------------
result_html = """
<h2>Results</h2>
{% for option, count in votes.items() %}
<p>{{ option }}: {{ count }}</p>
{% endfor %}
<a href="/">Logout</a>
"""

# ---------------- ROUTES ----------------

@app.route("/", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        voter_id = request.form.get("voter_id")
        aadhaar = request.form.get("aadhaar")
        fingerprint = request.form.get("fingerprint")

        user = users.get(voter_id)

        if not user:
            error = "Invalid Voter ID"
        elif user["aadhaar"] != aadhaar:
            error = "Aadhaar mismatch"
        elif user["fingerprint"] != fingerprint:
            error = "Fingerprint mismatch"
        elif user["voted"]:
            error = "You already voted!"
        else:
            session["user"] = voter_id
            return redirect(url_for("vote"))

    return render_template_string(login_html, error=error)

@app.route("/vote", methods=["GET", "POST"])
def vote():
    if "user" not in session:
        return redirect(url_for("login"))

    voter_id = session["user"]

    if request.method == "POST":
        choice = request.form.get("option")
        if choice in votes:
            votes[choice] += 1
            users[voter_id]["voted"] = True
            return redirect(url_for("results"))

    return render_template_string(vote_html, options=votes.keys())

@app.route("/results")
def results():
    return render_template_string(result_html, votes=votes)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)