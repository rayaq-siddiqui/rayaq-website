"""Sets the password for /blog/admin. Run it on the server, as the user the site runs as."""

import getpass
import sys

import blog
import blog_auth


def main():
    password = getpass.getpass("New blog password: ")
    if password != getpass.getpass("Type it again: "):
        sys.exit("Those didn't match. Nothing was changed.")
    try:
        blog_auth.set_password(password)
    except ValueError as error:
        sys.exit(f"{error} Nothing was changed.")
    print(f"Saved in {blog.database_path()}. Log in at https://rayaq.ca/blog/admin")


if __name__ == "__main__":
    main()
