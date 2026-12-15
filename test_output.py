import unittest

from output import format_output


class OutputTests(unittest.TestCase):
    def test_only_latest_command_after_directory_change(self):
        screen = "me@pc:~$ pwd\n/home/me\nme@pc:~$ cd /tmp\nme@pc:/tmp$ \n\n"
        result = format_output(screen, 10, True)
        self.assertEqual(result["command"], "cd /tmp")
        self.assertEqual(result["output"], "")
        self.assertTrue(result["prompt_returned"])

    def test_pending_input_and_truncation(self):
        result = format_output("(lab) a@b:~$ echo 你好\n1\n2\n3", 2, True)
        self.assertEqual(result["output"], "2\n3")
        self.assertTrue(result["truncated"])
        self.assertFalse(result["prompt_returned"])

    def test_no_guess_when_command_scrolled_off(self):
        self.assertIsNone(format_output("old output\na@b:~$ ", 10, True)["command"])

    def test_redact_before_selecting_tail(self):
        screen = ("me@pc:~$ export API_TOKEN=private1\nAuthorization: Bearer private2\n"
                  "https://name:private3@host\n-----BEGIN OPENSSH PRIVATE KEY-----\n"
                  "private4\n-----END OPENSSH PRIVATE KEY-----\nme@pc:~$ ")
        for mode in (False, True):
            self.assertNotIn("private", str(format_output(screen, 15, mode)))
