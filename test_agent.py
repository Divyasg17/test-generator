import unittest
from unittest.mock import patch, MagicMock
import json
from pathlib import Path
from agent import TextTransformationAgent, JUnitTestGeneratorAgent, UniversalTestGeneratorAgent


class TestTextTransformationAgent(unittest.TestCase):
    """Unit tests for TextTransformationAgent"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.agent = TextTransformationAgent()
        
    @patch('requests.post')
    def test_transform_text_success(self, mock_post):
        """Test successful text transformation"""
        # Mock successful API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "transformedText": "Dear John,\n\nCould you please review the report by tomorrow?\n\nThank you,\n[Your Name]",
            "option": "professional"
        }
        mock_post.return_value = mock_response
        
        # Test
        result = self.agent.transform_text(
            "hey john can you review the report by tomorrow thanks",
            "professional"
        )
        
        # Assertions
        self.assertIsNotNone(result)
        self.assertIn("transformedText", result)
        self.assertEqual(result["option"], "professional")
        mock_post.assert_called_once()
    
    @patch('requests.post')
    def test_transform_text_api_error(self, mock_post):
        """Test handling of API errors"""
        # Mock API error response
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_post.return_value = mock_response
        
        # Test
        result = self.agent.transform_text(
            "test text",
            "professional"
        )
        
        # Assertions
        self.assertIsNone(result)
    
    def test_transform_text_invalid_input(self):
        """Test handling of invalid inputs"""
        # Test empty text
        result = self.agent.transform_text("", "professional")
        self.assertIsNone(result)
        
        # Test None text
        result = self.agent.transform_text(None, "professional")
        self.assertIsNone(result)
        
        # Test None option
        result = self.agent.transform_text("test", None)
        self.assertIsNone(result)
    
    @patch('requests.post')
    def test_batch_transform(self, mock_post):
        """Test batch transformation"""
        # Mock successful API responses
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "transformedText": "Transformed text",
            "option": "professional"
        }
        mock_post.return_value = mock_response
        
        # Test
        texts = ["text1", "text2", "text3"]
        results = self.agent.batch_transform(texts, "professional")
        
        # Assertions
        self.assertEqual(len(results), 3)
        self.assertEqual(mock_post.call_count, 3)
        for result in results:
            self.assertIsNotNone(result)


class TestJUnitTestGeneratorAgent(unittest.TestCase):

    def setUp(self):
        self.temp_dir = Path('tmp_test_java_project').resolve()
        if self.temp_dir.exists():
            for child in self.temp_dir.glob('**/*'):
                if child.is_file():
                    child.unlink()
            for child in sorted(self.temp_dir.glob('**/*'), reverse=True):
                if child.is_dir():
                    child.rmdir()
        else:
            self.temp_dir.mkdir(parents=True)

    def tearDown(self):
        if self.temp_dir.exists():
            for child in self.temp_dir.glob('**/*'):
                if child.is_file():
                    child.unlink()
            for child in sorted(self.temp_dir.glob('**/*'), reverse=True):
                if child.is_dir():
                    child.rmdir()
            self.temp_dir.rmdir()

    def test_generate_tests_for_single_java_file(self):
        # sample java source
        java_code = '''package com.example;

public class Calculator {
    public int add(int a, int b) {
        return a + b;
    }

    private void helper() {
    }
}
'''
        src_file = self.temp_dir / 'Calculator.java'
        src_file.write_text(java_code, encoding='utf-8')

        agent = JUnitTestGeneratorAgent(str(self.temp_dir))
        generated = agent.write_tests()

        self.assertEqual(len(generated), 1)
        self.assertTrue((self.temp_dir / 'generated-tests' / 'com' / 'example' / 'CalculatorTest.java').exists())

        generated_code = (self.temp_dir / 'generated-tests' / 'com' / 'example' / 'CalculatorTest.java').read_text(encoding='utf-8')
        self.assertIn('public class CalculatorTest', generated_code)
        self.assertIn('void add_should_behave_as_expected()', generated_code)

    def test_generate_tests_for_python_file(self):
        py_code = '''def add(a, b):\n    return a + b\n\nclass Calculator:\n    def subtract(self, a, b):\n        return a - b\n'''
        src_path = self.temp_dir / 'calc.py'
        src_path.write_text(py_code, encoding='utf-8')

        agent = UniversalTestGeneratorAgent(str(self.temp_dir))
        generated = agent.write_tests()

        self.assertTrue((self.temp_dir / 'generated-tests' / 'python' / 'test_calc.py').exists())
        generated_code = (self.temp_dir / 'generated-tests' / 'python' / 'test_calc.py').read_text(encoding='utf-8')
        self.assertIn('def test_add()', generated_code)
        self.assertIn('class TestCalculator:', generated_code)


if __name__ == '__main__':
    unittest.main()
