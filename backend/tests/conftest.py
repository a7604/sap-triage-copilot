import os
import tempfile

# Must be set before app.db is imported anywhere.
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")
os.environ.setdefault("ANTHROPIC_API_KEY", "test-not-used")
