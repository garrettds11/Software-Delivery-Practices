#!/usr/bin/env python3
"""Password reset data flow as an OWASP pytm model (tested with pytm 1.4.1).

The elements and flows match data-flow-password-reset.yaml. To reuse it,
change the names, the boundary and the flows.

    pip install pytm==1.4.1                                  # Graphviz draws the picture
    python3 threat-model-password-reset.py --dfd | dot -Tpng -o dfd.png
    python3 threat-model-password-reset.py --json findings.json

pytm's findings are candidates, not a review. Controls you have not declared
are treated as missing. A person decides what applies and what is accepted.
"""

from pytm import TM, Actor, Boundary, Dataflow, Datastore, ExternalEntity, Server

tm = TM("Password reset")
tm.description = "A user resets a forgotten password by email."

system = Boundary("Your system")

user = Actor("User")
email = ExternalEntity("Email service")
web = Server("Web app")
web.inBoundary = system
db = Datastore("Account database")
db.inBoundary = system

Dataflow(user, web, "F1 Email address")
Dataflow(web, db, "F2 Hash of reset token and expiry")
Dataflow(db, web, "F3 Account record")
Dataflow(web, email, "F4 Address and reset link")
Dataflow(email, user, "F5 Reset email")
Dataflow(user, web, "F6 Token and new password")

if __name__ == "__main__":
    tm.process()
