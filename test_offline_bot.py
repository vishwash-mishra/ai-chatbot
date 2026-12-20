"""Tests for the offline bot. Run with:  python3 -m unittest -v

They check the parts that are easy to break: the calculator, the intent
matching, and that nothing needs the internet or an API key.
"""

import unittest

import offline_bot


class CalculatorTests(unittest.TestCase):
    def test_basic_math(self):
        self.assertEqual(offline_bot.calculate("what is 12 * 7"), "That comes to 84.")
        self.assertEqual(offline_bot.calculate("45 / 9"), "That comes to 5.")
        self.assertEqual(offline_bot.calculate("2 + 3 * 4"), "That comes to 14.")

    def test_decimals_stay_decimals(self):
        self.assertEqual(offline_bot.calculate("7 / 2"), "That comes to 3.5.")

    def test_divide_by_zero_is_handled(self):
        self.assertIn("divide by zero", offline_bot.calculate("5 / 0"))

    def test_plain_text_is_not_math(self):
        self.assertIsNone(offline_bot.calculate("hello"))
        self.assertIsNone(offline_bot.calculate("how are you"))

    def test_huge_power_is_refused(self):
        # 9**9**9 would hang the program, so the calculator refuses it.
        self.assertIsNone(offline_bot.calculate("9 ** 9 ** 9"))

    def test_code_is_not_executed(self):
        # The calculator only understands numbers and math operators.
        self.assertIsNone(offline_bot.calculate("__import__('os').system('echo hi')"))


class ReplyTests(unittest.TestCase):
    def test_greeting(self):
        reply = offline_bot.get_reply("hello")
        self.assertIsInstance(reply, str)
        self.assertTrue(len(reply) > 0)

    def test_joke(self):
        self.assertIn(offline_bot.get_reply("tell me a joke"), offline_bot.JOKES)

    def test_time_reply_mentions_your_computer(self):
        self.assertIn("your computer", offline_bot.get_reply("what time is it"))

    def test_unknown_message_gets_a_honest_fallback(self):
        reply = offline_bot.get_reply("quantum chromodynamics please")
        self.assertIn("do not know", reply)

    def test_empty_message(self):
        self.assertIn("did not catch", offline_bot.get_reply("   "))


if __name__ == "__main__":
    unittest.main()
