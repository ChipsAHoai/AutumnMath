import copy
from collections import Counter
import json
import math
import os
import random
from pathlib import Path
import runpy
import tempfile
from types import SimpleNamespace
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import Mock, patch

from nicegui import ui


# Load the real application without starting a server.
with patch.object(ui, 'run'):
    application = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'Autumn_Math_NiceGUI.py'))
MathQuizGame = application['MathQuizGame']


class HtmlCompatibilityTests(unittest.TestCase):
    def test_svg_container_supports_both_html_signatures(self):
        create = application['create_svg_container']
        element = Mock()
        element.classes.return_value = element

        def legacy_html(content=''):
            self.assertEqual(content, '')
            return element

        def modern_html(content='', *, sanitize):
            self.assertEqual(content, '')
            self.assertIs(sanitize, False)
            return element

        for html in (legacy_html, modern_html):
            with self.subTest(html=html.__name__), patch.dict(create.__globals__, {'ui': SimpleNamespace(html=html)}):
                self.assertIs(create(), element)

    def test_svg_container_with_installed_nicegui(self):
        element = application['create_svg_container']()
        self.addCleanup(element.delete)
        element.set_content('<svg xmlns="http://www.w3.org/2000/svg"></svg>')
        self.assertIn('<svg', element.content)


class KidFriendlyHelperTests(unittest.TestCase):
    def test_star_rating(self):
        star_rating = application['star_rating']
        self.assertEqual([star_rating(w) for w in (0, 1, 3, 4, 10)], [3, 2, 2, 1, 1])

    def test_format_duration(self):
        format_duration = application['format_duration']
        self.assertEqual(format_duration(42.4), '42s')
        self.assertEqual(format_duration(125), '2m 05s')
        self.assertEqual(format_duration(218943.52), '60h 49m')


class LearnPageTests(unittest.TestCase):
    def test_every_learn_page_exists_and_links_all_topics(self):
        topics = application['LEARN_TOPICS']
        self.assertLessEqual(set(application['LEARN_PAGES'].values()), set(topics))
        for page in topics:
            with self.subTest(page=page):
                html = (application['LEARN_DIR'] / page).read_text()
                self.assertTrue(html.startswith('<!doctype html>'))
                for other in topics:
                    self.assertIn(f'href="{other}"', html)


class QuizProgressTests(unittest.TestCase):
    def setUp(self):
        self.storage = {}
        self.ui = SimpleNamespace(notify=Mock(), timer=Mock())
        stats_dir = tempfile.TemporaryDirectory()
        self.addCleanup(stats_dir.cleanup)
        self.stats_path = Path(stats_dir.name) / 'data' / 'stats.json'
        self.globals_patch = patch.dict(MathQuizGame.start.__globals__, {
            'app': SimpleNamespace(storage=SimpleNamespace(user=self.storage)),
            'ui': self.ui,
            'STATS_PATH': self.stats_path,
        })
        self.globals_patch.start()
        self.addCleanup(self.globals_patch.stop)

    def quiz(self, total=3, ops=None):
        return MathQuizGame(total_problems=total, allowed_ops=ops or ['+'], name='test')

    def answer_correctly(self, quiz):
        quiz.input_text = str(quiz.solution)
        quiz.check_answer()

    def test_keyboard_entry_editing_and_submit(self):
        quiz = self.quiz()
        quiz.start()
        quiz.answer_label = Mock()
        key = application['handle_quiz_key']
        for char in '-12/3.5':
            key(quiz, char)
        self.assertEqual(quiz.input_text, '-12/3.5')
        key(quiz, 'Backspace')
        self.assertEqual(quiz.input_text, '-12/3.')
        quiz.answer_label.set_value.assert_called_with('-12/3.')
        key(quiz, 'Escape')
        self.assertEqual(quiz.input_text, '')
        key(quiz, 'Enter')
        self.assertEqual(quiz.wrong, 0)
        for char in str(quiz.solution):
            key(quiz, char)
        key(quiz, 'Enter')
        self.assertTrue(quiz.answer_pending)
        key(quiz, '9')
        self.assertEqual(quiz.input_text, '')
        self.ui.timer.assert_called_once()

    def test_keypad_delete_erases_one_character(self):
        quiz = self.quiz()
        quiz.start()
        quiz.answer_label = Mock()
        for char in '125':
            application['add_char'](quiz, char)
        application['delete_char'](quiz)
        self.assertEqual(quiz.input_text, '12')
        quiz.answer_label.set_value.assert_called_with('12')

    def test_big_scratchpad_keeps_the_problem_and_the_keyboard_down(self):
        quiz = self.quiz(ops=['fraction'])
        quiz.start()
        quiz.answer_label = Mock()
        quiz.scratch_problem = Mock()
        quiz.question = '5/6 + 1/3 = ? (simplify if possible)'  # random ones can simplify to whole numbers
        quiz.scratch_full = True
        quiz.update_ui()
        quiz.answer_label.run_method.assert_not_called()  # focusing would pop up the iPad keyboard
        self.assertIn('am-frac', quiz.scratch_problem.set_content.call_args[0][0])
        quiz.scratch_full = False
        quiz.update_ui()
        quiz.answer_label.run_method.assert_called_with('focus')

    def test_scratchpad_clears_for_each_new_problem_but_not_follow_ups(self):
        quiz = self.quiz(ops=['lcm'])
        quiz.scratchpad = Mock()
        quiz.start()
        self.assertEqual(quiz.scratchpad.run_method.call_count, 1)
        for _ in range(2):  # LCM's two follow-ups build on the same work, so it stays
            self.answer_correctly(quiz)
            quiz.advance_problem()
            self.assertEqual(quiz.scratchpad.run_method.call_count, 1)
        self.answer_correctly(quiz)
        quiz.advance_problem()  # on to the next problem
        self.assertEqual(quiz.current_index, 1)
        self.assertEqual(quiz.scratchpad.run_method.call_count, 2)
        quiz.scratchpad.run_method.assert_called_with('clear')

    def test_questions_show_stacked_fractions(self):
        stacked = application['stacked_fractions']
        self.assertEqual(stacked('5/6 + 1/3 = ?'),
                         '<span class="am-frac"><span>5</span><span>6</span></span> + '
                         '<span class="am-frac"><span>1</span><span>3</span></span> = ?')
        self.assertEqual(stacked('3 × 4 = ?'), '3 × 4 = ?')
        self.assertIn('&lt;', stacked('<b>'))

    def test_keyboard_ignores_shortcuts_repeats_and_keyup(self):
        quiz = self.quiz()
        quiz.start()
        for keydown, repeat, modifier in ((False, False, None), (True, True, None),
                                         (True, False, 'ctrl'), (True, False, 'meta'), (True, False, 'alt')):
            event = SimpleNamespace(
                action=SimpleNamespace(keydown=keydown, repeat=repeat),
                modifiers=SimpleNamespace(ctrl=modifier == 'ctrl', meta=modifier == 'meta', alt=modifier == 'alt'),
                key=SimpleNamespace(name='1'),
            )
            application['handle_keyboard_event'](quiz, event)
        self.assertEqual(quiz.input_text, '')

    def test_keyboard_ignores_input_before_start_and_after_completion(self):
        quiz = self.quiz()
        application['handle_quiz_key'](quiz, '1')
        self.assertEqual(quiz.input_text, '')
        quiz.start()
        quiz.current_index = quiz.total_problems
        application['handle_quiz_key'](quiz, '1')
        self.assertEqual(quiz.input_text, '')

    def test_native_answer_input_binding_focus_and_keypad(self):
        quiz = self.quiz()
        field = ui.input('Your answer').bind_value(quiz, 'input_text')
        quiz.answer_label = field
        self.addCleanup(field.delete)
        with patch.object(field, 'run_method') as run_method:
            quiz.start()
            self.assertTrue(field.enabled)
            run_method.assert_called_with('focus')
            # Native input changes and keypad changes share the same answer.
            field.set_value('12')
            self.assertEqual(quiz.input_text, '12')
            application['add_char'](quiz, '3')
            self.assertEqual(field.value, '123')
            application['clear_input'](quiz)
            self.assertEqual(field.value, '')
            field.set_value(str(quiz.solution))
            application['handle_quiz_key'](quiz, 'Enter')
            self.assertTrue(quiz.answer_pending)
            self.assertFalse(field.enabled)
            quiz.advance_problem()
            self.assertTrue(field.enabled)
            self.assertEqual(field.value, '')
            run_method.assert_called_with('focus')

    def test_start_saves_first_question(self):
        quiz = self.quiz()
        quiz.start()
        restored = self.quiz()
        restored.restore_progress(self.storage['test'])
        self.assertEqual(restored.question, quiz.question)
        self.assertEqual(restored.solution, quiz.solution)
        self.assertEqual(restored.start_time, quiz.start_time)

    def test_lcm_and_gcf_can_be_restored_and_answered(self):
        for op in ('lcm', 'gcf'):
            for a, b, lcm, gcf in ((12, 18, 36, 6), (10, 100, 100, 10), (97, 100, 9700, 1), (10, 10, 10, 10)):
                with self.subTest(op=op, a=a, b=b):
                    expected = lcm if op == 'lcm' else gcf
                    quiz = self.quiz(ops=[op])
                    with patch('handlers.common_multiples.random.randint', side_effect=[a, b]), \
                            patch('handlers.common_multiples.random.random', return_value=0):
                        quiz.start()
                    self.assertEqual(quiz.solution, expected)
                    self.assertIn(str(a), quiz.question)
                    self.assertIn(str(b), quiz.question)
                    restored = self.quiz(ops=[op])
                    restored.restore_progress(self.storage['test'])
                    self.assertEqual(restored.question, quiz.question)
                    # Reject a non-least multiple or a non-greatest common factor.
                    restored.input_text = str(expected * 2 if op == 'lcm' else (1 if expected > 1 else 2))
                    restored.check_answer()
                    self.assertFalse(restored.answer_pending)
                    self.assertEqual(restored.wrong, 1)
                    self.answer_correctly(restored)
                    self.assertTrue(restored.answer_pending)

    def test_refresh_during_correct_feedback_advances_once(self):
        quiz = self.quiz()
        quiz.start()
        self.answer_correctly(quiz)
        self.assertTrue(self.storage['test']['answer_pending'])
        restored = self.quiz()
        restored.restore_progress(copy.deepcopy(self.storage['test']))
        self.assertEqual(restored.current_index, 1)
        self.assertFalse(self.storage['test']['answer_pending'])
        restored.advance_problem()
        self.assertEqual(restored.current_index, 1)

    def gift_bag_quiz(self):
        import handlers.common_multiples as common
        quiz = self.quiz(total=1, ops=['gcf'])
        with patch.object(common, 'GCF_STORIES', (common.GCF_STORIES[0],)), \
                patch.object(common.random, 'randint', side_effect=[20, 42]):
            quiz.start()
        return quiz

    def test_every_story_has_follow_ups_and_finishes_after_refresh(self):
        import handlers.common_multiples as common
        for op, stories, answers in (
            ('lcm', common.LCM_STORIES, (420, 21, 10)),
            ('gcf', common.GCF_STORIES, (2, 10, 21)),
        ):
            for story in stories:
                with self.subTest(op=op, story=story):
                    quiz = self.quiz(total=1, ops=[op])
                    with patch.object(common.random, 'choice', side_effect=[op, story]), \
                            patch.object(common.random, 'randint', side_effect=[20, 42]):
                        quiz.start()
                    self.assertEqual(len(quiz.follow_up_questions), 2)
                    for answer in answers:
                        self.assertEqual(quiz.solution, answer)
                        self.assertEqual(quiz.current_index, 0)
                        self.answer_correctly(quiz)
                        restored = self.quiz(total=1, ops=[op])
                        with patch.object(os, 'makedirs'), patch('builtins.open', create=True):
                            restored.restore_progress(copy.deepcopy(self.storage['test']))
                        quiz = restored
                    self.assertEqual(quiz.current_index, 1)
                    self.assertIn('Finished!', quiz.question)
                    self.assertNotIn('test', self.storage)

    def test_old_saved_stories_get_follow_ups(self):
        import handlers.common_multiples as common
        for op, stories, answer, follow_answers in (
            ('lcm', common.LCM_STORIES, 288, [3, 4]),
            ('gcf', common.GCF_STORIES, 24, [4, 3]),
        ):
            for story in stories:
                for pending in (False, True):
                    with self.subTest(op=op, story=story, pending=pending):
                        quiz = self.quiz(ops=[op])
                        quiz.restore_progress({
                            'question': story.format(a=96, b=72),
                            'solution': str(answer), 'symbol': op,
                            'follow_up_questions': [], 'answer_pending': pending,
                        })
                        if pending:
                            self.assertEqual(quiz.solution, follow_answers[0])
                            self.assertEqual(len(quiz.follow_up_questions), 1)
                        else:
                            self.assertEqual([q['solution'] for q in quiz.follow_up_questions], follow_answers)
                        self.assertEqual(quiz.current_index, 0)

    def test_gift_bag_follow_ups_count_as_one_problem(self):
        quiz = self.gift_bag_quiz()
        for answer, text in ((2, 'greatest number of bags'), (10, 'How many pencils'), (21, 'How many erasers')):
            self.assertEqual(quiz.solution, answer)
            self.assertIn(text, quiz.question)
            self.assertEqual(quiz.current_index, 0)
            self.answer_correctly(quiz)
            with patch.object(os, 'makedirs'), patch('builtins.open', create=True):
                quiz.advance_problem()
        self.assertEqual(quiz.current_index, 1)
        self.assertIn('Finished!', quiz.question)
        self.assertNotIn('test', self.storage)

    def test_follow_ups_survive_refresh_before_and_after_advance(self):
        import json
        quiz = self.gift_bag_quiz()
        self.answer_correctly(quiz)
        restored = self.quiz(total=1, ops=['gcf'])
        restored.restore_progress(json.loads(json.dumps(self.storage['test'])))
        self.assertEqual(restored.solution, 10)
        self.assertEqual(restored.current_index, 0)
        again = self.quiz(total=1, ops=['gcf'])
        again.restore_progress(json.loads(json.dumps(self.storage['test'])))
        self.assertEqual(again.question, restored.question)
        again.input_text = '11'
        again.check_answer()
        self.assertEqual(again.wrong, 1)
        self.assertEqual(again.solution, 10)
        self.answer_correctly(again)
        again.advance_problem()
        self.assertEqual(again.solution, 21)
        self.assertEqual(again.current_index, 0)

    def test_delayed_advance_saves_new_question_and_blocks_double_submit(self):
        quiz = self.quiz()
        quiz.start()
        self.answer_correctly(quiz)
        self.answer_correctly(quiz)
        self.ui.timer.assert_called_once()
        self.ui.timer.call_args.args[1]()
        self.assertEqual(self.storage['test']['current_index'], 1)
        self.assertEqual(self.storage['test']['question'], quiz.question)
        self.assertEqual(self.storage['test']['solution'], str(quiz.solution))

    def test_fraction_decimal_percent_conversions(self):
        from fractions import Fraction
        import handlers.convert as convert
        import handlers.visuals as visuals
        # 3/11 rounds: 27.3% and 0.273; 3/8 comes out even.
        self.assertEqual(convert.rounded(Fraction(3, 11) * 100, 1), Fraction('27.3'))
        self.assertEqual(convert.rounded(Fraction(3, 11), 3), Fraction('0.273'))
        self.assertEqual(convert.decimal_text(Fraction(3, 8)), '0.375')

        def typed(quiz):  # the answer the way a kid would type it
            if 'simplest form' in quiz.question:
                return convert.fraction_text(quiz.solution)
            return convert.decimal_text(quiz.solution)

        for seed in range(60):
            convert.random.seed(seed)
            self.ui.timer.reset_mock()
            quiz = self.quiz(ops=['convert'])
            quiz.start()
            self.assertEqual(len(quiz.follow_up_questions), 1)
            ET.fromstring(visuals.build_svg(quiz.hint))
            first = quiz.question
            if 'simplest form' in first:
                # A fraction that isn't reduced, or a decimal where a fraction goes, is a nudge, not a miss.
                n, d = quiz.solution.numerator, quiz.solution.denominator
                quiz.input_text = f"{n * 2}/{d * 2}"
                quiz.check_answer()
                self.assertIn('simplest form', quiz.feedback)
                quiz.input_text = convert.decimal_text(quiz.solution)
                quiz.check_answer()
                self.assertIn('fraction', quiz.feedback)
                self.assertEqual(quiz.wrong, 0)
            quiz.input_text = typed(quiz)
            quiz.check_answer()
            self.assertTrue(quiz.answer_pending, (first, quiz.input_text, quiz.solution))
            self.ui.timer.call_args.args[1]()  # on to the second step
            self.assertNotEqual(quiz.question, first)
            self.assertNotIn('simplest form', quiz.question)
            ET.fromstring(visuals.build_svg(quiz.hint))
            # A fraction where a decimal or percent goes is a nudge, too.
            quiz.input_text = '1/2'
            quiz.check_answer()
            self.assertIn('not a fraction', quiz.feedback)
            quiz.input_text = typed(quiz) + ('%' if 'percent' in quiz.question else '')
            quiz.check_answer()
            self.assertTrue(quiz.answer_pending, (quiz.question, quiz.input_text, quiz.solution))
            self.assertEqual(quiz.wrong, 0)

    def test_wrong_answer_is_saved_without_advancing(self):
        quiz = self.quiz()
        quiz.start()
        quiz.input_text = str(quiz.solution + 1)
        quiz.check_answer()
        self.assertEqual(self.storage['test']['wrong'], 1)
        self.assertEqual(self.storage['test']['current_index'], 0)
        self.ui.timer.assert_not_called()

    def test_negative_integer_restores_and_can_be_answered(self):
        quiz = self.quiz(ops=['slope'])
        quiz.restore_progress({
            'solution': '-2', 'symbol': 'slope',
            'question': 'Slope through (0,2) and (1,0) = ? (fraction)',
        })
        self.assertEqual(quiz.solution, -2)
        self.assertEqual(quiz.slope_points, [(0, 2), (1, 0)])
        self.answer_correctly(quiz)
        self.assertTrue(quiz.answer_pending)

    def test_slope_save_restores_same_graph(self):
        quiz = self.quiz(ops=['slope'])
        quiz.start()
        # Mimic storage's JSON round-trip of tuples to lists.
        import json
        saved = json.loads(json.dumps(self.storage['test']))
        restored = self.quiz(ops=['slope'])
        import handlers.slope
        with patch.object(handlers.slope, 'draw_plot') as draw:
            restored.restore_progress(saved)
        draw.assert_called_once_with(restored)
        self.assertEqual(restored.slope_points, saved['slope_points'])
        self.assertEqual(restored.question, quiz.question)
        self.assertEqual(restored.solution, quiz.solution)

    def test_completion_clears_save_and_restart_resets_quiz(self):
        quiz = self.quiz(total=1)
        quiz.start()
        quiz.wrong = 4
        self.answer_correctly(quiz)
        with patch.object(os, 'makedirs'), patch('builtins.open', create=True) as output:
            quiz.advance_problem()
            output.assert_called_once()
        self.assertNotIn('test', self.storage)
        self.assertEqual(quiz.current_index, 1)
        quiz.check_answer()
        self.assertNotIn('test', self.storage)
        quiz.start()
        self.assertEqual(quiz.current_index, 0)
        self.assertEqual(quiz.wrong, 0)
        self.assertEqual(quiz.feedback, '')
        self.assertIsNotNone(quiz.solution)
        self.assertIn('test', self.storage)

    def test_picture_hint_appears_after_miss_and_survives_refresh(self):
        quiz = self.quiz(ops=['*'])
        quiz.start()
        self.assertEqual(quiz.hint['kind'], 'dots')
        self.assertEqual(quiz.hint_level, 0)
        quiz.input_text = str(quiz.solution + 1)
        quiz.check_answer()
        self.assertEqual(quiz.hint_level, 1)
        restored = self.quiz(ops=['*'])
        restored.restore_progress(copy.deepcopy(self.storage['test']))
        self.assertEqual(restored.hint, quiz.hint)
        self.assertEqual(restored.hint_level, 1)
        self.answer_correctly(restored)
        restored.advance_problem()
        self.assertEqual(restored.hint_level, 0)
        # Saves from before stepped hints stored a yes/no flag.
        old = self.quiz(ops=['*'])
        old.restore_progress({'question': '3 × 5 = ?', 'solution': '15', 'symbol': '*', 'hint_shown': True})
        self.assertEqual(old.hint_level, 1)

    def test_saves_from_before_hints_get_a_picture(self):
        import handlers.common_multiples as common
        cases = [('+', '47 + 25 = ?', {'kind': 'blocks', 'a': 47, 'b': 25, 'op': '+'}),
                 ('-', '75 - 56 = ?', {'kind': 'blocks', 'a': 75, 'b': 56, 'op': '-'}),
                 ('*', '3 × 5 = ?', {'kind': 'dots', 'a': 3, 'b': 5})]
        for op, stories in (('lcm', common.LCM_STORIES), ('gcf', common.GCF_STORIES)):
            for story in stories:
                cases.append((op, story.format(a=96, b=72), {'kind': 'venn', 'a': 96, 'b': 72}))
                for follow_up in common.make_follow_ups(op, story, 96, 72):
                    cases.append((op, follow_up['question'], {'kind': 'venn', 'a': 96, 'b': 72}))
        for op, question, hint in cases:
            with self.subTest(question=question):
                quiz = self.quiz(ops=[op])
                quiz.restore_progress({'question': question, 'solution': '1', 'symbol': op,
                                       'follow_up_questions': [{'question': 'next', 'solution': 1}]})
                self.assertEqual(quiz.hint, hint)

    def test_common_factor_of_one_is_rare(self):
        import handlers.common_multiples as common
        with patch.object(common.random, 'randint', side_effect=[97, 100, 12, 18]), \
                patch.object(common.random, 'random', return_value=0.5):
            self.assertEqual(common.pick_pair(), (12, 18))
        with patch.object(common.random, 'randint', side_effect=[97, 100]), \
                patch.object(common.random, 'random', return_value=0.05):
            self.assertEqual(common.pick_pair(), (97, 100))
        ones = sum(math.gcd(*common.pick_pair()) == 1 for _ in range(2000))
        self.assertLess(ones, 2000 * 0.2)

    def test_show_me_button_reveals_each_kind_of_picture(self):
        import handlers.visuals
        for op, kind in (('+', 'blocks'), ('-', 'blocks'), ('*', 'dots'), ('lcm', 'venn'), ('gcf', 'venn')):
            with self.subTest(op=op):
                quiz = self.quiz(ops=[op])
                quiz.start()
                quiz.show_hint()
                self.assertEqual(quiz.hint_level, 1)
                self.assertEqual(quiz.hint['kind'], kind)
                self.assertIn('<svg', handlers.visuals.build_svg(quiz.hint))

    def test_percent_word_problems_ask_for_the_part_then_the_total(self):
        import handlers.percent as percent
        expected = {  # story index: (part, total) for $48 at the given percent
            0: (15, '7.20', '40.80'), 1: (6, '2.88', '50.88'), 2: (12, '5.76', '53.76'),
            3: (25, '12', '36'), 4: (3, '1.44', '49.44'),
        }
        for index, (pct, part, total) in expected.items():
            story = percent.PART_STORIES[index]
            with self.subTest(story=story[0]):
                quiz = self.quiz(total=1, ops=['percent'])
                with patch.object(percent.random, 'random', return_value=0.9), \
                        patch.object(percent.random, 'choice', side_effect=['percent', story, pct]), \
                        patch.object(percent.random, 'randint', return_value=48):
                    quiz.start()
                self.assertIn('$48', quiz.question)
                self.assertEqual(quiz.hint_level, 0)
                quiz.input_text = f'${part}'
                quiz.check_answer()
                self.assertTrue(quiz.answer_pending)
                quiz.advance_problem()
                self.assertIn(f'is ${part}', quiz.question)
                # A refresh mid-problem keeps the follow-up.
                restored = self.quiz(total=1, ops=['percent'])
                restored.restore_progress(copy.deepcopy(self.storage['test']))
                restored.input_text = total
                with patch.object(os, 'makedirs'), patch('builtins.open', create=True):
                    restored.check_answer()
                    restored.advance_problem()
                self.assertIn('Finished!', restored.question)

    def test_percent_word_problems_can_ask_for_the_percent(self):
        import handlers.percent as percent
        quiz = self.quiz(ops=['percent'])
        with patch.object(percent.random, 'random', return_value=0.1), \
                patch.object(percent.random, 'choice', side_effect=['percent', percent.FIND_PERCENT_STORIES[0], 25]), \
                patch.object(percent.random, 'randint', return_value=3):
            quiz.start()
        self.assertIn('$60', quiz.question)
        self.assertIn('$15 off', quiz.question)
        self.assertEqual(quiz.follow_up_questions, [])
        quiz.input_text = '25%'
        quiz.check_answer()
        self.assertTrue(quiz.answer_pending)

    def test_percent_hints_never_say_the_answer(self):
        import re
        import xml.dom.minidom
        import handlers.percent as percent
        import handlers.visuals as visuals
        for _ in range(300):
            quiz = SimpleNamespace(clear_plot=lambda: None, follow_up_questions=[])
            percent.generate(quiz)
            if quiz.hint['kind'] != 'percent':
                continue  # working backwards and interest have their own test
            for step in (1, 2):
                svg = visuals.build_svg(quiz.hint, step)
                xml.dom.minidom.parseString(svg)
                texts = re.findall(r'>([^<]+)</text>', svg)
                if 'pct' in quiz.hint:
                    answers = {percent.money(quiz.solution), percent.money(quiz.follow_up_questions[0]['solution'])}
                    self.assertFalse([t for t in texts if t.split(' = ')[-1] in answers], (texts, answers))
                else:
                    self.assertFalse([t for t in texts if f'{quiz.solution}%' in t and t != '100%'], texts)
                    self.assertNotIn('<line', svg)

    def test_venn_hints_reveal_one_step_at_a_time(self):
        import handlers.visuals as visuals
        quiz = self.quiz(ops=['gcf'])
        quiz.start()
        a, b = quiz.hint['a'], quiz.hint['b']
        factored = visuals._factorization(a)
        steps = []
        for _ in range(4):
            quiz.input_text = '0'
            quiz.check_answer()
            steps.append(visuals.build_svg(quiz.hint, quiz.hint_level))
        self.assertEqual(quiz.hint_level, 3)
        self.assertIn('Equal pieces or groups means the GCF.', steps[0])
        self.assertNotIn(factored, steps[0])
        self.assertIn(factored, steps[1])
        self.assertNotIn('GCF: multiply', steps[1])
        self.assertIn('GCF: multiply', steps[2])
        self.assertEqual(steps[2], steps[3])

    def test_venn_hint_puts_shared_factors_in_the_middle(self):
        import handlers.visuals as visuals
        self.assertEqual(visuals.prime_factors(96), [2, 2, 2, 2, 2, 3])
        svg = visuals.factor_bins_svg(64, 81)
        self.assertIn('>none</text>', svg)  # nothing in the shared bin

    def test_times_table_list_practices_each_table(self):
        quiz = MathQuizGame(total_problems=200, allowed_ops=['*'], name='test',
                            multiplication_range=(1, 10), times_table=[3, 4])
        quiz.start()
        tables = set()
        for _ in range(200):
            quiz.generate_problem()
            a, b = quiz.hint['a'], quiz.hint['b']
            self.assertTrue({3, 4} & {a, b})
            self.assertEqual(quiz.solution, a * b)
            tables |= {3, 4} & {a, b}
        self.assertEqual(tables, {3, 4})

    def test_new_hints_step_through_without_the_answer(self):
        import re
        import xml.dom.minidom
        import handlers.visuals as visuals
        for op, kind in (('hard_alg', 'scale'), ('multi_alg', 'scale'), ('slope', 'slope'),
                         ('fraction', 'fraction'), ('*', 'dots')):
            for _ in range(20):
                quiz = self.quiz(ops=[op])
                quiz.start()
                self.assertEqual(quiz.hint['kind'], kind)
                steps = visuals.hint_steps(quiz.hint)
                for _ in range(steps):
                    quiz.show_hint()
                    svg = visuals.build_svg(quiz.hint, quiz.hint_level)
                    xml.dom.minidom.parseString(svg)
                    if kind == 'scale':
                        answer = str(quiz.solution).replace('-', '−')
                        texts = re.findall(r'>([^<]+)</text>', svg)
                        self.assertNotIn(f'x = {answer}', texts)
                        self.assertNotIn(f'{answer} = x', texts)
                self.assertEqual(quiz.hint_level, steps)

    def test_line_equations_are_answered_in_pieces(self):
        import re
        import xml.dom.minidom
        from fractions import Fraction
        import handlers.line_eq as line_eq
        import handlers.visuals as visuals
        kinds = set()
        for _ in range(200):
            quiz = SimpleNamespace(clear_plot=lambda: None, follow_up_questions=[], after_correct=None,
                                   question_svg=None)
            line_eq.generate(quiz)
            pieces = [(quiz.question, quiz.solution, quiz.hint)] + [
                (f['question'], f['solution'], f['hint']) for f in quiz.follow_up_questions]
            finished = quiz.follow_up_questions[-1]['after'] if quiz.follow_up_questions else quiz.after_correct
            # The finished equation is right: every point mentioned or drawn sits on it.
            eq = re.search(r'y = [^ ]+(?: [+−] \d+)?', finished).group()
            line = eq.replace('−', '-').replace('y = ', '')
            slope_text, _, rest = line.partition('x')
            slope = Fraction({'': '1', '-': '-1'}.get(slope_text, slope_text))
            intercept = Fraction(rest.replace(' ', '') or '0')
            text = quiz.question + (quiz.question_svg or '')
            for x, y in re.findall(r'\((-?\d+), (-?\d+)\)', text):
                self.assertEqual(slope * int(x) + intercept, int(y), quiz.question)
            answers = [Fraction(str(s)) for _, s, _ in pieces]
            self.assertIn(intercept, answers)
            kinds.add(('graph' if quiz.question_svg else 'text', len(pieces)))
            for _, solution, hint in pieces:
                for step in range(1, visuals.hint_steps(hint) + 1):
                    svg = visuals.build_svg(hint, step)
                    xml.dom.minidom.parseString(svg)
                    if hint['kind'] == 'intercept':  # the b hint never says what b is
                        self.assertNotIn(f'b = {line_eq.signed(intercept)}', re.findall(r'>([^<]+)</text>', svg))
        # Reading, two points, point and slope, and the graph all come up.
        self.assertEqual(kinds, {('text', 2), ('text', 1), ('graph', 2)})

    def test_line_equation_follow_up_switches_hint_and_shows_the_equation(self):
        import handlers.line_eq as line_eq
        quiz = self.quiz(ops=['line_eq'])
        with patch.object(line_eq.random, 'random', return_value=0.9):
            quiz.start()
        self.assertEqual(quiz.hint['kind'], 'slope')
        self.answer_correctly(quiz)
        quiz.advance_problem()
        self.assertEqual(quiz.hint['kind'], 'intercept')
        self.assertTrue(quiz.after_correct.startswith('✅ So the line is y = '))
        # A refresh keeps the follow-up's hint and closing message.
        restored = self.quiz(ops=['line_eq'])
        restored.restore_progress(copy.deepcopy(self.storage['test']))
        self.assertEqual((restored.hint, restored.after_correct), (quiz.hint, quiz.after_correct))
        restored.input_text = str(restored.solution)
        restored.check_answer()
        self.assertEqual(restored.feedback, quiz.after_correct)

    def test_weighted_times_tables(self):
        import handlers.arithmetic as arithmetic
        tables = {2: 2, 3: 2, 4: 2, 5: 2, 6: 2, 7: 15}
        quiz = SimpleNamespace(clear_plot=lambda: None, multiplication_range=(1, 10), times_table=tables)
        picks = Counter()
        for _ in range(6000):
            with patch.object(arithmetic.random, 'random', return_value=0.9):  # table always comes first
                arithmetic.times(quiz)
            picks[quiz.hint['a']] += 1
            self.assertEqual(quiz.solution, quiz.hint['a'] * quiz.hint['b'])
        self.assertEqual(set(picks), {2, 3, 4, 5, 6, 7})
        self.assertAlmostEqual(picks[7] / 6000, 0.6, delta=0.03)
        for table in (2, 3, 4, 5, 6):
            self.assertAlmostEqual(picks[table] / 6000, 0.08, delta=0.02)

    def test_missing_factor_times_problems(self):
        import re
        import handlers.arithmetic as arithmetic
        import handlers.visuals as visuals
        quiz = SimpleNamespace(clear_plot=lambda: None, multiplication_range=(2, 10), times_table={4: 1, 9: 1},
                               missing_factor=0.4)
        backwards = 0
        for _ in range(3000):
            arithmetic.times(quiz)
            match = re.fullmatch(r"(\d+|__) × (\d+|__) = (\d+)", quiz.question)
            if not match:
                self.assertRegex(quiz.question, r"^\d+ × \d+ = \?$")
                continue
            backwards += 1
            a, b, total = match.groups()
            known = int(b if a == "__" else a)
            self.assertIn(known, (4, 9))  # the table's number is the one shown
            self.assertEqual(known * quiz.solution, int(total))
            self.assertTrue(2 <= quiz.solution <= 10)
            self.assertEqual(quiz.hint, {"kind": "missing", "a": known, "total": int(total)})
            ET.fromstring(visuals.build_svg(quiz.hint))
        self.assertAlmostEqual(backwards / 3000, 0.4, delta=0.04)
        quiz.missing_factor = 0  # off by default for everyone else
        for _ in range(200):
            arithmetic.times(quiz)
            self.assertRegex(quiz.question, r"^\d+ × \d+ = \?$")

    def test_two_digit_multiplication_with_a_break_apart_hint(self):
        import re
        import handlers.arithmetic as arithmetic
        import handlers.visuals as visuals
        quiz = SimpleNamespace(clear_plot=lambda: None, multiplication_range=(2, 10), times_table={8: 1, 9: 1},
                               missing_factor=0.4, multiply_range=(11, 99))
        straight = 0
        for _ in range(2000):
            arithmetic.times(quiz)
            match = re.fullmatch(r"(\d+) × (\d+) = \?", quiz.question)
            if not match:  # missing factor: still the facts
                self.assertTrue(2 <= quiz.solution <= 10)
                continue
            straight += 1
            small, big = sorted(map(int, match.groups()))
            self.assertIn(small, (8, 9))
            self.assertTrue(11 <= big <= 99)  # only one number has two digits
            self.assertEqual(quiz.solution, small * big)
            self.assertEqual(quiz.hint, {"kind": "split", "a": small, "b": big})
            for step in range(1, visuals.hint_steps(quiz.hint) + 1):
                svg = visuals.build_svg(quiz.hint, step)
                ET.fromstring(svg)
                self.assertNotIn(f">{quiz.solution}<", svg)  # the parts, never the answer
        self.assertGreater(straight, 1000)
        # Division stays on the facts.
        for _ in range(200):
            arithmetic.divide(quiz)
            self.assertTrue(2 <= quiz.solution <= 10)

    def test_division_is_a_fraction_by_the_times_tables(self):
        import re
        import handlers.arithmetic as arithmetic
        import handlers.visuals as visuals
        quiz = SimpleNamespace(clear_plot=lambda: None, multiplication_range=(2, 10), times_table={4: 1, 9: 1})
        for _ in range(500):
            arithmetic.divide(quiz)
            self.assertNotIn('÷', quiz.question)
            total, divisor = map(int, re.fullmatch(r"(\d+)/(\d+) = \?", quiz.question).groups())
            self.assertIn(divisor, (4, 9))
            self.assertEqual(divisor * quiz.solution, total)
            self.assertTrue(2 <= quiz.solution <= 10)
            ET.fromstring(visuals.build_svg(quiz.hint))
        # On the page it's drawn as a stacked fraction: 28 over a bar over 4.
        self.assertIn('am-frac', application['stacked_fractions']('28/4 = ?'))

    def test_weighted_ops_pick_by_weight(self):
        quiz = MathQuizGame(total_problems=100, allowed_ops={'*': 2, '÷': 1}, name='test',
                            multiplication_range=(2, 10), times_table={9: 1})
        quiz.start()
        picks = Counter()
        for _ in range(3000):
            quiz.generate_problem()
            picks[quiz.symbol] += 1
            self.assertIsNotNone(quiz.solution)
        self.assertAlmostEqual(picks['÷'] / 3000, 1 / 3, delta=0.04)

    def test_proportions_have_whole_answers_and_safe_hints(self):
        import re
        import xml.dom.minidom
        import handlers.proportion as proportion
        import handlers.visuals as visuals
        spots = set()
        for _ in range(300):
            quiz = SimpleNamespace(clear_plot=lambda: None)
            proportion.generate(quiz)
            a, b, c, d = [quiz.solution if v is None else v for v in quiz.hint['values']]
            self.assertEqual(a * d, b * c, quiz.question)
            spots.add(quiz.hint['missing'])
            for step in (1, 2):
                svg = visuals.build_svg(quiz.hint, step)
                xml.dom.minidom.parseString(svg)
                self.assertNotIn(f'x = {quiz.solution}', re.findall(r'>([^<]+)</text>', svg))
        self.assertEqual(spots, {0, 1, 2, 3})  # x shows up in every spot

    def test_unit_conversions_use_the_table(self):
        import xml.dom.minidom
        from fractions import Fraction
        import handlers.units as units
        import handlers.visuals as visuals
        for _ in range(300):
            quiz = SimpleNamespace(clear_plot=lambda: None)
            units.generate(quiz)
            hint = quiz.hint
            fact = units.TABLES[hint['family']][hint['row']]
            amount, per = Fraction(hint['amount']), Fraction(fact[4])
            exact = amount * per if hint['from_big'] else amount / per
            self.assertEqual(quiz.solution, units.nearest_tenth(exact) if hint['rounded'] else exact, quiz.question)
            self.assertEqual(hint['rounded'], 'Round to the nearest tenth' in quiz.question)
            self.assertIn(units.table_row(fact), quiz.question_svg)  # the row she needs is in the table
            for step in (1, 2):
                xml.dom.minidom.parseString(visuals.build_svg(hint, step))
        # Decimal answers are typed like 2.5 and checked exactly.
        quiz = self.quiz(ops=['unit'])
        quiz.start()
        quiz.solution = Fraction(5, 2)
        quiz.input_text = '2.5'
        quiz.check_answer()
        self.assertTrue(quiz.answer_pending)

    def test_working_backwards_interest_and_percent_error(self):
        import re
        import xml.dom.minidom
        from fractions import Fraction
        import handlers.percent as percent
        import handlers.visuals as visuals
        for _ in range(300):
            quiz = SimpleNamespace(clear_plot=lambda: None, follow_up_questions=[])
            percent.working_backwards(quiz)
            hint = quiz.hint
            # The price she paid really is the original with the percent taken off or added on.
            self.assertEqual(Fraction(quiz.solution) * (100 + hint['sign'] * hint['pct']) / 100, hint['paid'])
            self.assertTrue(20 <= quiz.solution <= 200, quiz.question)
            for step in (1, 2):
                svg = visuals.build_svg(hint, step)
                xml.dom.minidom.parseString(svg)
                self.assertNotIn(percent.money(quiz.solution), svg)

            quiz = SimpleNamespace(clear_plot=lambda: None, follow_up_questions=[])
            percent.simple_interest(quiz)
            p, r, t = quiz.hint['p'], quiz.hint['r'], quiz.hint['t']
            self.assertEqual(quiz.solution, p * r * t / 100)
            self.assertEqual(quiz.follow_up_questions[0]['solution'], p + quiz.solution)
            for step in (1, 2):
                texts = re.findall(r'>([^<]+)</text>', visuals.build_svg(quiz.hint, step))
                for answer in (quiz.solution, p + quiz.solution):
                    self.assertFalse([x for x in texts if x.endswith(f'= {percent.money(answer)}')], texts)

            quiz = SimpleNamespace(clear_plot=lambda: None, follow_up_questions=[])
            percent.percent_error(quiz)
            hint = quiz.hint
            self.assertEqual(Fraction(hint['part'] * 100, hint['whole']), quiz.solution)
            for step in (1, 2):
                svg = visuals.build_svg(hint, step)
                xml.dom.minidom.parseString(svg)
                self.assertNotIn(f'{quiz.solution}%<', svg)
                if not hint['money']:
                    self.assertNotIn('$', svg)

    def test_minus_x_equations_balance_and_cancel_with_an_add(self):
        import xml.dom.minidom
        import handlers.balance as balance
        import handlers.hard_alg as hard_alg
        import handlers.visuals as visuals
        with patch.object(hard_alg.random, 'choices', return_value=['b-ax=cx+d']):
            for _ in range(200):
                quiz = SimpleNamespace(clear_plot=lambda: None)
                hard_alg.generate(quiz)
                left, right = quiz.hint['L'], quiz.hint['R']
                self.assertEqual(balance.evaluate(left, quiz.solution), balance.evaluate(right, quiz.solution))
                states = balance.solve(left, right)
                self.assertTrue(states[1]['move'].startswith('Add '), states[1]['move'])
                last = states[-1]
                self.assertIn({'t': 'x', 'n': 1}, last['L'] + last['R'])  # it ends at x = answer
                for step in range(1, visuals.hint_steps(quiz.hint) + 1):
                    xml.dom.minidom.parseString(visuals.build_svg(quiz.hint, step))
        self.assertEqual(balance.eq_text([balance.K(7), balance.X(-3)], [balance.X(2), balance.K(-8)]),
                         '7 − 3x = 2x − 8')

    def test_circles_and_volume(self):
        import re
        import xml.dom.minidom
        from fractions import Fraction
        import handlers.geometry as geometry
        import handlers.visuals as visuals
        asks = set()
        for _ in range(1000):
            quiz = SimpleNamespace(clear_plot=lambda: None)
            geometry.generate(quiz)
            hint = quiz.hint
            asks.add((hint['shape'], hint['ask']))
            self.assertLessEqual(len(answer_digits := geometry.number(quiz.solution).partition('.')[2]), 2, quiz.question)
            self.assertNotIn('in in?', quiz.question)
            xml.dom.minidom.parseString(quiz.question_svg)
            answer = geometry.number(quiz.solution)
            for step in (1, 2):
                svg = visuals.build_svg(hint, step)
                xml.dom.minidom.parseString(svg)
                texts = re.findall(r'>([^<]+)</text>', svg)
                self.assertFalse([t for t in texts if re.search(rf'= {re.escape(answer)}( |$)', t)], (quiz.question, texts))
        self.assertEqual(asks, {('circle', 'area'), ('circle', 'circumference'), ('circle', 'diameter'),
                                ('circle', 'radius'), ('box', 'volume'), ('box', 'height'), ('cylinder', 'volume')})
        quiz = self.quiz(ops=['geometry'])
        quiz.start()
        quiz.solution = Fraction('1130.4')
        quiz.input_text = '1,130.4'
        quiz.check_answer()
        self.assertTrue(quiz.answer_pending)

    def test_chain_conversions_use_three_facts_and_hints_hide_the_answer(self):
        import xml.dom.minidom
        from fractions import Fraction
        import handlers.chain as chain
        import handlers.visuals as visuals
        seen = set()
        for _ in range(1500):
            quiz = SimpleNamespace(clear_plot=lambda: None)
            chain.generate(quiz)
            hint = quiz.hint
            _, units, pers = chain.CHAINS[hint['chain']]
            seen.add((hint['chain'], hint['down']))
            amount, product = Fraction(hint['amount']), pers[0] * pers[1] * pers[2]
            self.assertEqual(quiz.solution, amount * product if hint['down'] else amount / product, quiz.question)
            self.assertGreaterEqual(quiz.solution, Fraction(1, 1000))
            self.assertLessEqual(len(chain.number(quiz.solution).partition('.')[2]), 3, quiz.question)
            for i in range(3):  # every fact she needs is in the question's picture
                self.assertIn(chain.fact_text(units[i], units[i + 1], pers[i]), quiz.question_svg)
            answer = chain.amount_text(quiz.solution)
            # The answer may only show up as a number that's already in the problem (2 in "1 pint = 2 cups").
            given = {chain.amount_text(amount), '1', *(chain.number(p) for p in pers)}
            for step in (1, 2):
                svg = visuals.build_svg(hint, step)
                xml.dom.minidom.parseString(svg)
                if answer not in given:
                    self.assertNotIn(f'>{answer}<', svg)
                self.assertNotIn(f'= {answer}', svg)
        # Every chain comes up going down; every chain without decimals also comes up going up.
        self.assertEqual(seen, {(i, d) for i, c in enumerate(chain.CHAINS) for d in (True, False)
                                if d or all(Fraction(p).denominator == 1 for p in c[2])})
        # Answers can be typed with commas, the way the question writes big numbers.
        quiz = self.quiz(ops=['chain'])
        quiz.start()
        quiz.solution = 172800
        quiz.input_text = '172,800'
        quiz.check_answer()
        self.assertTrue(quiz.answer_pending)

    def story_quiz(self, name='test'):
        quiz = MathQuizGame(total_problems=15, allowed_ops=['*'], name=name, story=True)
        quiz.end_card = SimpleNamespace(visible=False)
        quiz.end_title_label, quiz.end_avatar_label, quiz.end_stars_label = Mock(), Mock(), Mock()
        quiz.end_details_label, quiz.end_message_label = Mock(), Mock()
        return quiz

    def test_story_never_waits_on_a_missing_problem(self):
        # Molly's saved voyage said a problem was due but had none: every answer was a miss and a detour.
        quiz = self.story_quiz()
        quiz.start()
        quiz.choose_route(0)
        while quiz.choosing:  # a lucky route skips the problem
            quiz.choose_route(0)
        saved = json.loads(json.dumps(self.storage['test']))
        saved.update(question='', solution='None', symbol='')

        quiz.question, quiz.solution, quiz.input_text = '', None, '5'
        length = quiz.voyage['length']
        quiz.check_answer()
        self.assertEqual((quiz.voyage['length'], quiz.wrong), (length, 0))  # Enter with no problem isn't a miss

        restored = self.story_quiz()
        restored.restore_progress(saved)
        self.assertEqual(restored.voyage['phase'], 'solve')
        self.assertRegex(restored.question, r'^\d+ × \d+ = \?$')
        self.assertEqual(self.storage['test']['question'], restored.question)
        pos = restored.voyage['pos']
        self.answer_correctly(restored)
        self.assertEqual(restored.voyage['pos'], pos + 1)

        # Moving on while a problem is still due brings a new problem, not a blank one.
        restored.voyage['phase'] = 'solve'
        restored.answer_pending = True
        restored.advance_problem()
        self.assertRegex(restored.question, r'^\d+ × \d+ = \?$')

    def test_story_voyage_plays_to_the_end(self):
        import json
        import random
        import story
        rng = random.Random(3)
        seen_lucky = seen_detour = seen_adventure = 0
        for n in range(400):
            theme = list(story.THEMES)[n % len(story.THEMES)]
            voyage = story.new_voyage(theme, 'pip', rng)
            self.assertEqual(voyage['theme'], theme)
            self.assertEqual((voyage['phase'], len(voyage['paths'])), ('choose', 2))
            for _ in range(500):
                if voyage['phase'] == 'done':
                    break
                if voyage['phase'] == 'choose':
                    for path in voyage['paths']:
                        self.assertNotIn('{', story.route_label(voyage, path))
                        seen_adventure += 'adventure' in path
                    pos = voyage['pos']
                    lucky = voyage['paths'][0]['lucky']
                    needs_problem = story.choose(voyage, 0, rng)
                    if lucky:  # a lucky route passes a stop with no problem
                        seen_lucky += 1
                        self.assertEqual(voyage['pos'], pos + 1)
                    else:
                        self.assertTrue(needs_problem)
                    continue
                if rng.random() < 0.25:
                    length, boss_hp = voyage['length'], voyage['boss_hp']
                    story.missed(voyage, rng)
                    if voyage['phase'] == 'boss':
                        self.assertEqual(voyage['boss_hp'], min(boss_hp + 1, story.BOSS_MAX_HP))
                    else:  # a miss adds a detour stop
                        seen_detour += 1
                        self.assertEqual(voyage['length'], length + 1)
                else:
                    story.solved(voyage, rng)
                self.assertNotIn('{', voyage['tale'])
                json.dumps(voyage)  # saves with the rest of the quiz
                if n % 25 == 0:
                    ET.fromstring(story.voyage_svg(voyage))
            self.assertTrue(voyage['won'])
        self.assertTrue(seen_lucky and seen_detour)
        self.assertTrue(seen_adventure > 1000)  # about half of all routes
        self.assertTrue(30 < seen_lucky < 1000)

    def test_story_mode_picks_a_route_then_answers_until_right(self):
        quiz = self.story_quiz()
        quiz.start()
        # The voyage opens with two routes and no problem yet; answers are ignored until she picks.
        self.assertTrue(quiz.choosing)
        self.assertEqual(quiz.question, '')
        quiz.input_text = '1'
        quiz.check_answer()
        self.assertFalse(quiz.answer_pending)
        quiz.voyage['paths'][0]['lucky'] = False
        quiz.choose_route(0)
        self.assertFalse(quiz.choosing)
        self.assertTrue(quiz.question)
        question, solution, length = quiz.question, quiz.solution, quiz.voyage['length']
        # A miss keeps the same problem, makes the trouble worse and adds a detour.
        quiz.input_text = str(solution + 1)
        quiz.check_answer()
        self.assertEqual((quiz.question, quiz.solution), (question, solution))
        self.assertEqual(quiz.voyage['length'], length + 1)
        self.assertEqual((quiz.life, quiz.wrong), (10, 1))  # no hearts lost in story mode
        # A refresh keeps the same story and problem.
        restored = self.story_quiz()
        restored.restore_progress(copy.deepcopy(self.storage['test']))
        self.assertEqual((restored.question, restored.voyage), (question, quiz.voyage))
        self.answer_correctly(restored)
        restored.advance_problem()
        self.assertTrue(restored.choosing)
        self.assertEqual(restored.voyage['pos'], 1)
        # A refresh between stops keeps the routes on offer.
        again = self.story_quiz()
        again.restore_progress(copy.deepcopy(self.storage['test']))
        self.assertTrue(again.choosing)
        self.assertEqual(again.voyage['paths'], restored.voyage['paths'])
        # Saves from before story mode start a new voyage instead of failing.
        old = copy.deepcopy(self.storage['test'])
        old.pop('voyage')
        with self.assertRaises(ValueError):
            self.story_quiz().restore_progress(old)
        # A decimal answer (like 8.0 grams) survives a refresh instead of wiping the voyage.
        decimal = copy.deepcopy(self.storage['test'])
        decimal.update(question='How many grams? 8 g', solution='8.0', voyage=restored.voyage | {'phase': 'boss'})
        back = self.story_quiz()
        back.restore_progress(decimal)
        self.assertEqual(back.solution, 8.0)
        back.input_text = '8'
        back.check_answer()
        self.assertTrue(back.answer_pending)

    def test_story_mode_beats_the_boss_and_counts_a_win(self):
        import notify
        quiz = self.story_quiz()
        quiz.start()
        sent = []
        with patch.object(notify, 'send_in_background', side_effect=lambda subject, body: sent.append(subject)), \
                patch.object(os, 'makedirs'), patch('builtins.open', create=True):
            for _ in range(200):
                if not quiz.in_play:
                    break
                if quiz.choosing:
                    quiz.choose_route(0)
                    continue
                self.answer_correctly(quiz)
                quiz.advance_problem()
        self.assertEqual(quiz.voyage['phase'], 'done')
        self.assertTrue(quiz.voyage['won'])
        self.assertEqual(quiz.defeated, 15 - quiz.voyage['lucky'])  # 12 stops and 3 boss hits, less lucky skips
        self.assertEqual(json.loads(self.stats_path.read_text())['test']['wins'], 1)
        self.assertEqual(len(sent), 1)
        self.assertIn('pirate voyage', sent[0])
        self.assertTrue(quiz.end_card.visible)
        self.assertNotIn('test', self.storage)  # a finished voyage clears the save

    def test_story_mode_never_runs_out_of_hearts(self):
        quiz = self.story_quiz()
        quiz.start()
        quiz.voyage['paths'][0]['lucky'] = False
        quiz.choose_route(0)
        question, length = quiz.question, quiz.voyage['length']
        # Any number of misses and hints: the same problem stays and the way just gets longer.
        for _ in range(8):
            quiz.show_hint()
            quiz.input_text = str(quiz.solution + 1)
            quiz.check_answer()
        self.assertEqual((quiz.life, quiz.wrong, quiz.question), (10, 8, question))
        self.assertEqual(quiz.voyage['length'], length + 8)
        self.assertEqual(quiz.voyage['phase'], 'solve')
        self.assertTrue(quiz.in_play)
        # In the boss fight a miss makes the boss need one more hit, up to 5.
        quiz.voyage['phase'] = 'boss'
        for _ in range(4):
            quiz.input_text = str(quiz.solution + 1)
            quiz.check_answer()
        self.assertEqual(quiz.voyage['boss_hp'], 5)
        self.assertTrue(quiz.in_play)

    def test_story_theme_picks_the_crew_words_and_length(self):
        import story
        # Molly starts in space with Stardust; Autumn starts with the pirates.
        molly = self.story_quiz('molly')
        self.assertEqual((application['get_theme']('molly').ID, application['get_avatar']('molly')), ('space', 'stardust'))
        self.assertEqual((application['get_theme']('autumn').ID, application['get_avatar']('autumn')), ('pirates', 'kit'))
        molly.start()
        self.assertEqual((molly.voyage['theme'], molly.voyage['captain'], molly.voyage['length']), ('space', 'stardust', 27))
        self.assertTrue(molly.voyage['tale'])
        self.assertIn(molly.voyage['port'], story.THEMES['space'].PORTS)
        trip = {'dir': 'up', 'place': 0, 'lucky': False}
        self.assertTrue(story.route_label(molly.voyage, trip).startswith('🚀 Fly up toward '))
        # Switching story keeps a captain for each one; a crew member from the other story isn't used.
        application['set_theme']('molly', 'pirates')
        self.assertEqual(application['get_avatar']('molly'), 'kit')
        application['set_avatar']('molly', 'pip')
        application['set_theme']('molly', 'space')
        self.assertEqual(application['get_avatar']('molly'), 'stardust')
        application['set_avatar']('molly', 'bolt')
        application['set_theme']('molly', 'pirates')
        self.assertEqual(application['get_avatar']('molly'), 'pip')
        # In the Heroes story each girl starts as herself.
        application['set_theme']('molly', 'heroes')
        application['set_theme']('autumn', 'heroes')
        self.assertEqual((application['get_avatar']('molly'), application['get_avatar']('autumn')), ('molly', 'autumn'))
        self.assertEqual(application['own_captain']('someone', story.THEMES['heroes']), 'autumn')
        application['set_theme']('molly', 'pirates')
        # The voyage in progress keeps its own story even after a switch.
        self.assertEqual(molly.theme.ID, 'space')
        # Every adventure's lines fill in with every cast member.
        for theme in story.THEMES.values():
            voyage = story.new_voyage(theme.ID, theme.DEFAULT_CAPTAIN)
            for i, adventure in enumerate(theme.ADVENTURES):
                for key, options in theme.CAST.items():
                    for option in options:
                        cast = {k: v[0] for k, v in theme.CAST.items()} | {key: option}
                        path = {'dir': theme.DIRECTIONS[0], 'place': 0, 'lucky': False, 'adventure': i, 'cast': cast}
                        lines = [story.route_label(voyage, path)] + [
                            story._fill(adventure[part], voyage, 'here', cast) for part in ('scene', 'win', 'lucky')] + [
                            story._fill(line, voyage, 'here', cast) for line in adventure['worse']]
                        for line in lines:
                            self.assertNotIn('{', line)
                            self.assertTrue(line.strip())
        # In the Heroes theme each villain brings their own quest, lair and treasure.
        import heroes
        self.assertEqual(len(heroes.QUESTS), len(heroes.VILLAINS))
        for seed in range(30):
            voyage = story.new_voyage('heroes', 'molly', rng=random.Random(seed))
            quest = heroes.QUESTS[voyage['boss']]
            self.assertEqual(voyage['quest'], voyage['boss'])
            self.assertEqual((voyage['island'], voyage['treasure']), (quest['island'], quest['treasure']))
            self.assertIn(heroes.VILLAINS[voyage['boss']][0].lower(), voyage['tale'].lower())
        # Every crew member and villain draws.
        for theme in story.THEMES.values():
            for crew_id in theme.CREW:
                ET.fromstring(story.crew_svg(crew_id, 80))
            for i in range(len(theme.VILLAINS)):
                ET.fromstring(story.villain_svg({'theme': theme.ID, 'boss': i}, 80))
            ET.fromstring(story.treasure_route_svg(theme.ID, 3, 7, theme.DEFAULT_CAPTAIN, 'caption'))

    def test_times_table_practice(self):
        quiz = MathQuizGame(total_problems=200, allowed_ops=['*'], name='test',
                            multiplication_range=(1, 10), times_table=3)
        quiz.start()
        seen = set()
        for _ in range(200):
            quiz.generate_problem()
            a, b = quiz.hint['a'], quiz.hint['b']
            self.assertIn(3, (a, b))
            self.assertEqual(quiz.solution, a * b)
            seen.add((a, b))
        other = {a if b == 3 else b for a, b in seen}
        self.assertEqual(other, set(range(1, 11)))
        self.assertTrue({(3, 7), (7, 3)} & seen and any(a != 3 for a, b in seen))

    def test_battle_misses_cost_two_hearts_and_hints_cost_one(self):
        quiz = self.quiz(ops=['lcm'])
        quiz.start()
        self.assertEqual(quiz.life, 10)
        self.assertEqual(quiz.enemy_hp, 3)  # the story plus two follow-ups
        quiz.show_hint()
        self.assertEqual((quiz.life, quiz.hint_level), (9, 1))
        quiz.input_text = '0'
        quiz.check_answer()
        # The miss costs 2; the hint step it opens is free.
        self.assertEqual((quiz.life, quiz.hint_level), (7, 2))
        quiz.show_hint()
        quiz.show_hint()  # already at the last hint step: no charge
        self.assertEqual((quiz.life, quiz.hint_level), (6, 3))
        restored = self.quiz(ops=['lcm'])
        restored.restore_progress(copy.deepcopy(self.storage['test']))
        self.assertEqual((restored.life, restored.enemy, restored.enemy_hp), (6, quiz.enemy, 3))

    def test_correct_answers_hit_the_enemy_until_it_is_beaten(self):
        quiz = self.gift_bag_quiz()
        enemy = quiz.enemy
        for hp_left in (2, 1, 0):
            self.answer_correctly(quiz)
            self.assertEqual(quiz.enemy, enemy)  # the same enemy through the follow-ups
            self.assertEqual(quiz.enemy_hp, hp_left)
            with patch.object(os, 'makedirs'), patch('builtins.open', create=True):
                quiz.advance_problem()
        self.assertEqual(quiz.defeated, 1)
        self.assertEqual(quiz.life, 10)

    def test_running_out_of_hearts_is_game_over(self):
        quiz = self.quiz(total=15, ops=['*'])
        quiz.start()
        quiz.end_card = SimpleNamespace(visible=False)
        quiz.end_title_label, quiz.end_avatar_label, quiz.end_stars_label = Mock(), Mock(), Mock()
        quiz.end_details_label, quiz.end_message_label = Mock(), Mock()
        with patch.object(os, 'makedirs'), patch('builtins.open', create=True) as scores:
            for _ in range(5):
                quiz.input_text = str(quiz.solution + 1)
                quiz.check_answer()
            scores.assert_called_once()
        self.assertEqual(quiz.life, 0)
        self.assertIn('Game over', quiz.question)
        self.assertTrue(quiz.end_card.visible)
        quiz.end_title_label.set_text.assert_called_with('💀 Game over!')
        self.assertNotIn('test', self.storage)
        # No more answers or hints once the game is over.
        quiz.input_text = '1'
        quiz.check_answer()
        quiz.show_hint()
        self.assertEqual((quiz.wrong, quiz.life), (5, 0))
        quiz.start()
        self.assertEqual((quiz.life, quiz.wrong, quiz.current_index), (10, 0, 0))
        self.assertFalse(quiz.end_card.visible)

    def win_quiz(self, quiz=None):
        quiz = quiz or self.quiz(total=1, ops=['*'])
        quiz.start()
        self.answer_correctly(quiz)
        with patch.object(os, 'makedirs'), patch('builtins.open', create=True):
            quiz.advance_problem()
        return quiz

    def test_seven_wins_earn_a_treat(self):
        record = MathQuizGame.start.__globals__['record_result']
        for win in range(1, 7):
            self.win_quiz()
            self.assertEqual(MathQuizGame.start.__globals__['kid_stats']('test')['streak'], win)
        quiz = self.quiz(total=1, ops=['*'])
        quiz.end_card = SimpleNamespace(visible=False)
        quiz.end_title_label, quiz.end_avatar_label, quiz.end_stars_label = Mock(), Mock(), Mock()
        quiz.end_details_label, quiz.end_message_label = Mock(), Mock()
        self.win_quiz(quiz)
        quiz.end_title_label.set_text.assert_called_with('🎁 FREE TREAT! 🎁')
        stats = json.loads(self.stats_path.read_text())['test']
        self.assertEqual((stats['wins'], stats['streak'], stats['treats']), (7, 0, 1))
        # The next treat needs another 7 wins.
        self.assertFalse(record('test', won=True)['treat'])

    def test_every_finished_game_sends_one_email(self):
        import notify
        sent = []
        with patch.object(notify, 'send_in_background', side_effect=lambda subject, body: sent.append((subject, body))):
            for _ in range(7):
                self.win_quiz()
        subjects = [subject for subject, _ in sent]
        # One email per win; the seventh is the treat email, with that game's results inside.
        self.assertEqual(len(subjects), 7)
        self.assertTrue(all(s.startswith('✅ Test finished a math game ⭐') for s in subjects[:6]), subjects)
        self.assertEqual(subjects[6], '🎁 Test earned free treat #1!')
        self.assertIn('Practiced: times tables', sent[6][1])
        self.assertIn('Wins toward the next treat: 6 of 7', sent[5][1])

    def test_game_over_sends_an_email(self):
        import notify
        sent = []
        quiz = self.quiz(ops=['lcm', 'gcf'])
        quiz.start()
        with patch.object(notify, 'send_in_background', side_effect=lambda subject, body: sent.append((subject, body))), \
                patch.object(os, 'makedirs'), patch('builtins.open', create=True):
            quiz.life = 0
            quiz.game_over()
        self.assertEqual(sent[0][0], "💀 Test's math game ended early")
        self.assertIn('Practiced: LCM, GCF', sent[0][1])
        self.assertIn('ran out of hearts after beating 0 of 3', sent[0][1])

    def test_email_uses_gmail_settings_and_is_skipped_when_not_set(self):
        import notify
        with patch.dict(os.environ, {}, clear=True), patch.object(notify.smtplib, 'SMTP') as smtp:
            self.assertFalse(notify.send_email('hi', 'there'))
            smtp.assert_not_called()
        settings = {'NOTIFY_EMAIL_TO': 'parent@example.com', 'SMTP_USER': 'me@gmail.com', 'SMTP_PASSWORD': 'app-pass'}
        with patch.dict(os.environ, settings, clear=True), patch.object(notify.smtplib, 'SMTP') as smtp:
            self.assertTrue(notify.send_email('🎁 Treat!', 'body'))
            smtp.assert_called_once_with('smtp.gmail.com', 587, timeout=20)
            server = smtp.return_value.__enter__.return_value
            server.login.assert_called_once_with('me@gmail.com', 'app-pass')
            message = server.send_message.call_args.args[0]
            self.assertEqual((message['To'], message['Subject']), ('parent@example.com', '🎁 Treat!'))

    def test_game_over_keeps_wins_toward_a_treat(self):
        for _ in range(3):
            self.win_quiz()
        quiz = self.quiz(total=15, ops=['*'])
        quiz.start()
        with patch.object(os, 'makedirs'), patch('builtins.open', create=True):
            for _ in range(5):
                quiz.input_text = str(quiz.solution + 1)
                quiz.check_answer()
        stats = json.loads(self.stats_path.read_text())['test']
        self.assertEqual((stats['wins'], stats['streak'], stats['games_over']), (3, 3, 1))
        for _ in range(4):
            self.win_quiz()
        stats = json.loads(self.stats_path.read_text())['test']
        self.assertEqual((stats['wins'], stats['streak'], stats['treats']), (7, 0, 1))

    def test_treat_progress_banner(self):
        progress = MathQuizGame.start.__globals__['treat_progress']
        self.assertEqual(progress({'streak': 3}), '3 of 7 wins · 4 more to the castle 🎁')
        import xml.dom.minidom
        road = MathQuizGame.start.__globals__['castle_road_svg']
        for wins in range(7):
            svg = road(wins, '🦄')
            xml.dom.minidom.parseString(svg)
            self.assertEqual(svg.count('fill="#facc15"'), wins)  # one gold stone per win

    def test_finishing_shows_end_card_with_stars(self):
        quiz = self.quiz(total=1)
        quiz.end_card = SimpleNamespace(visible=False)
        quiz.end_avatar_label, quiz.end_stars_label, quiz.end_details_label, quiz.end_message_label = (
            Mock() for _ in range(4))
        quiz.start()
        quiz.wrong = 2
        self.answer_correctly(quiz)
        with patch.object(os, 'makedirs'), patch('builtins.open', create=True):
            quiz.advance_problem()
        self.assertTrue(quiz.end_card.visible)
        quiz.end_stars_label.set_text.assert_called_once_with('⭐⭐')
        quiz.start()
        self.assertFalse(quiz.end_card.visible)

    def test_learn_link_points_at_the_matching_page(self):
        quiz = self.quiz(ops=['percent'])
        quiz.learn_button = SimpleNamespace(visible=False, props=Mock())
        quiz.update_ui()
        self.assertFalse(quiz.learn_button.visible)
        quiz.start()
        self.assertTrue(quiz.learn_button.visible)
        quiz.learn_button.props.assert_called_with('href=/learn/percent.html')
        quiz.symbol = 'decimal_multi_div'
        quiz.update_ui()
        self.assertFalse(quiz.learn_button.visible)

    def test_refresh_after_final_answer_finishes_quiz(self):
        quiz = self.quiz(total=1)
        quiz.start()
        self.answer_correctly(quiz)
        restored = self.quiz(total=1)
        with patch.object(os, 'makedirs'), patch('builtins.open', create=True):
            restored.restore_progress(copy.deepcopy(self.storage['test']))
        self.assertEqual(restored.current_index, 1)
        self.assertNotIn('test', self.storage)
        self.assertIn('Finished!', restored.question)


if __name__ == '__main__':
    unittest.main()
