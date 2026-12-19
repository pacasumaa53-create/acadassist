"""AcadAssist database package.

Supporting component: assessment history storage.

The database is used only to save assessment history. It never participates
in decision-making; all decisions come from the IF-THEN rules in the engine
package.

Modules in this package:
    db.py - SQLite helpers built on Python's standard sqlite3 module (no ORM).
"""
