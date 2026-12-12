import tempfile
import unittest
from pathlib import Path

import config
import database
from pdf_generator import generate_pdf


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.original = config.DATABASE_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        config.DATABASE_PATH = Path(self.temp_dir.name) / "test.db"
        database.init_db()

    def tearDown(self):
        config.DATABASE_PATH = self.original
        self.temp_dir.cleanup()

    def test_conversation_lifecycle(self):
        conversation_id = database.create_conversation("Math")
        database.add_message(conversation_id, "user", "Solve 2+2")
        database.add_message(conversation_id, "assistant", "The answer is 4.")

        self.assertEqual(database.get_messages(conversation_id)[1]["content"], "The answer is 4.")
        database.rename_conversation(conversation_id, "Arithmetic")
        self.assertEqual(database.get_conversation(conversation_id)["title"], "Arithmetic")
        database.clear_conversation(conversation_id)
        self.assertEqual(database.get_messages(conversation_id), [])

    def test_assignment_save(self):
        database.save_assignment("Test", "Question", "Answer")
        with database.connect() as con:
            row = con.execute("SELECT * FROM assignments").fetchone()
        self.assertEqual(row["answer"], "Answer")

    def test_pdf_generation(self):
        pdf = generate_pdf("Test answer", "A first line.\nA second line.")
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertGreater(len(pdf), 100)


if __name__ == "__main__":
    unittest.main()
