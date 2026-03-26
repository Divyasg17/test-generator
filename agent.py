import requests
import json
from typing import Optional, Dict, Any, List
import logging
import os
import re
import subprocess
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TextTransformationAgent:
    """Agent for transforming text using external API"""
    
    def __init__(self, api_url: str = "https://ais-dev-7gweucrwrzylji2pnsniym-449642126692.asia-east1.run.app/api/transform"):
        """
        Initialize the agent with API endpoint.
        
        Args:
            api_url: The API endpoint URL for text transformation
        """
        self.api_url = api_url
        self.timeout = 30  # seconds
        
    def transform_text(
        self, 
        text: str, 
        option: str = "professional"
    ) -> Optional[Dict[str, Any]]:
        """
        Transform text using the external API.
        
        Args:
            text: The raw email content or text to transform
            option: The transformation option (e.g., "professional")
            
        Returns:
            Dictionary with 'transformedText' and 'option' keys, or None if failed
        """
        try:
            # Validate inputs
            if not text or not isinstance(text, str):
                logger.error("Text must be a non-empty string")
                return None
                
            if not option or not isinstance(option, str):
                logger.error("Option must be a non-empty string")
                return None
            
            # Prepare request
            request_payload = {
                "text": text,
                "option": option
            }
            
            headers = {
                "Content-Type": "application/json"
            }
            
            logger.info(f"Sending request to {self.api_url}")
            logger.debug(f"Payload: {json.dumps(request_payload, indent=2)}")
            
            # Make API call
            response = requests.post(
                self.api_url,
                json=request_payload,
                headers=headers,
                timeout=self.timeout
            )
            
            # Check response status
            if response.status_code == 200:
                # Check if response has content
                if not response.text:
                    logger.error("API returned empty response body")
                    return None
                
                result = response.json()
                logger.info("Successfully transformed text")
                logger.debug(f"Response: {json.dumps(result, indent=2)}")
                return result
            else:
                logger.error(f"API error: Status {response.status_code}")
                logger.error(f"Response body: {response.text if response.text else '(empty)'}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error(f"Request timeout after {self.timeout} seconds")
            return None
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error: {str(e)}")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {str(e)}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode response JSON: {str(e)}")
            logger.error(f"Response text was: {response.text if response.text else '(empty)'}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return None
    
    def batch_transform(
        self, 
        texts: list, 
        option: str = "professional"
    ) -> list:
        """
        Transform multiple texts.
        
        Args:
            texts: List of texts to transform
            option: The transformation option
            
        Returns:
            List of transformed results
        """
        results = []
        for idx, text in enumerate(texts, 1):
            logger.info(f"Processing text {idx}/{len(texts)}")
            result = self.transform_text(text, option)
            results.append(result)
        return results


class JUnitTestGeneratorAgent:
    """Agent for generating JUnit test stubs from Java sources"""

    METHOD_PATTERN = re.compile(
        r'^(?:\s*)(public|protected|private)\s+(?:static\s+|final\s+|synchronized\s+|abstract\s+)*'  # modifier
        r'([\w\<\>\[\]]+)\s+'  # return type
        r'(\w+)\s*'  # method name
        r'\(([^)]*)\)\s*'  # params
        r'(?:throws\s+[\w\.,\s]+)?\s*\{',
        re.MULTILINE
    )

    CLASS_PATTERN = re.compile(r'^(?:\s*)(public\s+)?(class|interface|enum)\s+(\w+)', re.MULTILINE)

    PACKAGE_PATTERN = re.compile(r'^(?:\s*)package\s+([\w\.]+);', re.MULTILINE)

    def __init__(self, project_root: str = '.'):
        self.project_root = Path(project_root).resolve()
        self.output_root = self.project_root / 'generated-tests'

    def discover_java_files(self) -> List[Path]:
        """Discover Java source files in the project"""
        java_files = list(self.project_root.rglob('*.java'))
        logger.info(f"Discovered {len(java_files)} Java source files")
        return java_files

    def parse_java_source(self, path: Path) -> Dict[str, Any]:
        """Parse a Java file for package/class/method signatures"""
        content = path.read_text(encoding='utf-8', errors='ignore')

        package = None
        p = self.PACKAGE_PATTERN.search(content)
        if p:
            package = p.group(1)

        cls = None
        class_match = self.CLASS_PATTERN.search(content)
        if class_match:
            cls = class_match.group(3)

        methods = []
        for m in self.METHOD_PATTERN.finditer(content):
            method_name = m.group(3)
            return_type = m.group(2)
            params = m.group(4).strip()
            # skip constructors
            if cls and method_name == cls:
                continue
            methods.append({'name': method_name, 'return_type': return_type, 'params': params})

        return {'package': package, 'class': cls, 'methods': methods, 'source_path': path}

    def generate_test_code(self, meta: Dict[str, Any]) -> str:
        """Generate JUnit 5 test class code text"""
        pkg = meta.get('package')
        cls = meta.get('class')
        methods = meta.get('methods', [])

        test_cls_name = f"{cls}Test" if cls else 'GeneratedTest'
        lines = []

        if pkg:
            lines.append(f"package {pkg};")
            lines.append('')

        lines.extend([
            'import org.junit.jupiter.api.Test;',
            'import static org.junit.jupiter.api.Assertions.*;',
            '',
            f'public class {test_cls_name} ' + '{'
        ])

        if not methods:
            lines.append('    @Test')
            lines.append('    void testPlaceholder() {')
            lines.append('        // TODO: Add tests for this class')
            lines.append('        assertTrue(true);')
            lines.append('    }')
            lines.append('}')
            return '\n'.join(lines)

        for method in methods:
            method_name = method['name']
            safe_name = re.sub('[^a-zA-Z0-9_]', '_', method_name)
            lines.append('')
            lines.append('    @Test')
            lines.append(f'    void {safe_name}_should_behave_as_expected() ' + '{')
            lines.append('        // TODO: initialize inputs and expected outputs')
            lines.append(f'        // {cls} sut = new {cls}();')
            lines.append('        // var actual = sut.' + method_name + '(' + '/* args */' + ');')
            lines.append('        // assertEquals(expected, actual);')
            lines.append('        assertTrue(true);')
            lines.append('    }')

        lines.append('}')
        return '\n'.join(lines)

    def write_tests(self) -> List[Path]:
        """Generate and write test files under generated-tests"""
        java_files = self.discover_java_files()
        generated_paths = []
        self.output_root.mkdir(parents=True, exist_ok=True)

        for java_file in java_files:
            meta = self.parse_java_source(java_file)
            if not meta.get('class'):
                logger.debug(f"Skipping file {java_file} (no class found)")
                continue

            test_code = self.generate_test_code(meta)
            # Mirror package path if available
            dest_dir = self.output_root
            if meta.get('package'):
                dest_dir = dest_dir / meta['package'].replace('.', os.sep)

            dest_dir.mkdir(parents=True, exist_ok=True)
            dest_file = dest_dir / f"{meta['class']}Test.java"
            dest_file.write_text(test_code, encoding='utf-8')
            generated_paths.append(dest_file)
            logger.info(f"Generated test: {dest_file}")

        return generated_paths

    def run_maven_tests(self) -> bool:
        """Run `mvn test` in the project root if pom.xml exists"""
        pom_path = self.project_root / 'pom.xml'
        if not pom_path.exists():
            logger.warning('No pom.xml found; cannot run Maven tests automatically')
            return False

        result = subprocess.run(
            ['mvn', 'test'],
            cwd=str(self.project_root),
            capture_output=True,
            text=True,
            check=False
        )

        logger.info('Maven test stdout: %s', result.stdout)
        logger.info('Maven test stderr: %s', result.stderr)

        return result.returncode == 0


class UniversalTestGeneratorAgent:
    """Agent for generating test stubs for multi-language projects (Java + Python)"""

    PY_FUNCTION_PATTERN = re.compile(r'^\s*def\s+(\w+)\s*\([^\)]*\):', re.MULTILINE)
    PY_CLASS_PATTERN = re.compile(r'^\s*class\s+(\w+)\s*(?:\([^\)]*\))?\s*:', re.MULTILINE)

    def __init__(self, project_root: str = '.'):
        self.project_root = Path(project_root).resolve()
        self.output_root = self.project_root / 'generated-tests'

    def discover_source_files(self) -> List[Path]:
        java_files = list(self.project_root.rglob('*.java'))
        python_files = list(self.project_root.rglob('*.py'))
        # Exclude generated-tests from recursive discovery
        python_files = [p for p in python_files if 'generated-tests' not in p.parts]
        source_files = java_files + python_files
        logger.info(f"Discovered {len(source_files)} source files (Java+Python)")
        return source_files

    def parse_source_file(self, path: Path) -> Optional[Dict[str, Any]]:
        ext = path.suffix.lower()
        if ext == '.java':
            # Use existing JUnit parser if available
            parser = JUnitTestGeneratorAgent(str(self.project_root))
            return parser.parse_java_source(path)

        if ext == '.py':
            content = path.read_text(encoding='utf-8', errors='ignore')
            classes = self.PY_CLASS_PATTERN.findall(content)
            functions = self.PY_FUNCTION_PATTERN.findall(content)
            module = path.stem
            return {
                'language': 'python',
                'module': module,
                'classes': classes,
                'functions': functions,
                'source_path': path
            }

        return None

    def generate_python_test_code(self, meta: Dict[str, Any]) -> str:
        mod = meta.get('module', 'module')
        classes = meta.get('classes', [])
        functions = meta.get('functions', [])

        lines = ['import pytest', '']

        if classes:
            for cls_name in classes:
                lines.append(f'class Test{cls_name}:')
                lines.append('    def test_placeholder(self):')
                lines.append('        # TODO: instantiate and assert class behavior')
                lines.append('        assert True')
                lines.append('')

        if functions:
            for fn in functions:
                lines.append(f'def test_{fn}():')
                lines.append('    # TODO: set up and call function')
                lines.append('    assert True')
                lines.append('')

        if not classes and not functions:
            lines.append('def test_placeholder():')
            lines.append('    # TODO: add tests for this module')
            lines.append('    assert True')

        return '\n'.join(lines).strip() + '\n'

    def generate_java_test_code(self, meta: Dict[str, Any]) -> str:
        # Reuse the old Java generator, if available.
        # Build minimal meta for JUnit generator
        return JUnitTestGeneratorAgent(str(self.project_root)).generate_test_code(meta)

    def write_tests(self) -> List[Path]:
        source_files = self.discover_source_files()
        generated = []
        for src in source_files:
            ext = src.suffix.lower()
            meta = self.parse_source_file(src)
            if not meta:
                continue

            if ext == '.java':
                if not meta.get('class'):
                    continue
                test_content = self.generate_java_test_code(meta)
                dest_dir = self.output_root
                if meta.get('package'):
                    dest_dir = dest_dir / meta['package'].replace('.', os.sep)
                dest_dir.mkdir(parents=True, exist_ok=True)
                dest_file = dest_dir / f"{meta['class']}Test.java"
                dest_file.write_text(test_content, encoding='utf-8')
                generated.append(dest_file)
                logger.info(f"Generated Java test: {dest_file}")

            elif ext == '.py':
                test_content = self.generate_python_test_code(meta)
                dest_dir = self.output_root / 'python'
                rel_dir = src.parent.relative_to(self.project_root)
                if rel_dir.parts:
                    dest_dir = dest_dir / rel_dir
                dest_dir.mkdir(parents=True, exist_ok=True)
                file_name = f"test_{src.name}"
                dest_file = dest_dir / file_name
                dest_file.write_text(test_content, encoding='utf-8')
                generated.append(dest_file)
                logger.info(f"Generated Python test: {dest_file}")

        return generated

    def run_system_tests(self) -> bool:
        """Run both Java and Python system tests when possible"""
        py_result = subprocess.run(
            ['pytest', '-q'],
            cwd=str(self.project_root),
            capture_output=True,
            text=True,
            check=False
        )
        logger.info('Pytest stdout: %s', py_result.stdout)
        logger.info('Pytest stderr: %s', py_result.stderr)

        java_result = self.run_maven_tests() if (self.project_root / 'pom.xml').exists() else True
        return py_result.returncode == 0 and java_result


def main():
    """Example usage of the TextTransformationAgent"""
    
    # Initialize agent
    agent = TextTransformationAgent()
    
    # Example 1: Single text transformation
    print("\n=== Example 1: Single Text Transformation ===")
    sample_text = "hey john can you review the report by tomorrow thanks"
    print(f"\nInput text: {sample_text}")
    print(f"Option: professional\n")
    
    result = agent.transform_text(sample_text, "professional")
    if result:
        print(f"✓ Transformation successful!")
        print(f"Transformed text:\n{result.get('transformedText', 'N/A')}")
        print(f"Option: {result.get('option', 'N/A')}")
    else:
        print("✗ Transformation failed")
    
    # Example 2: Batch transformation
    print("\n\n=== Example 2: Batch Transformation ===")
    sample_texts = [
        "hey john can you review the report by tomorrow thanks",
        "yo what's up let me know asap",
        "hi can we meet next week"
    ]
    print(f"Processing {len(sample_texts)} texts...\n")
    
    batch_results = agent.batch_transform(sample_texts, "professional")
    for idx, result in enumerate(batch_results, 1):
        if result:
            print(f"Text {idx} - ✓ Success")
            print(f"  Transformed: {result.get('transformedText', 'N/A')[:80]}...")
        else:
            print(f"Text {idx} - ✗ Failed")


if __name__ == "__main__":
    main()
