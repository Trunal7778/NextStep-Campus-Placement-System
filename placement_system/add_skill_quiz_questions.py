"""
Add sample skill quiz questions
Run this to populate the database with MCQ questions for skills
"""
from app import create_app
from app.models import db
from app.models.skill import Skill
from app.models.skill_quiz import SkillQuizQuestion

def add_sample_questions():
    app = create_app()
    with app.app_context():
        # Sample questions for different skills
        questions_data = {
            'C': [
                {
                    'question': 'What is the correct syntax to declare a pointer in C?',
                    'options': {'A': 'int *ptr;', 'B': 'int ptr*;', 'C': 'pointer int ptr;', 'D': 'int &ptr;'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which header file is used for input/output operations in C?',
                    'options': {'A': 'stdlib.h', 'B': 'stdio.h', 'C': 'string.h', 'D': 'math.h'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the size of int data type in C (on most systems)?',
                    'options': {'A': '1 byte', 'B': '2 bytes', 'C': '4 bytes', 'D': '8 bytes'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which function is used to allocate memory dynamically in C?',
                    'options': {'A': 'alloc()', 'B': 'malloc()', 'C': 'calloc()', 'D': 'Both B and C'},
                    'correct': 'D',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What does the -> operator do in C?',
                    'options': {'A': 'Pointer to structure member access', 'B': 'Greater than comparison', 'C': 'Arrow assignment', 'D': 'Bit shift right'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used to define a constant in C?',
                    'options': {'A': 'constant', 'B': 'const', 'C': 'define', 'D': 'final'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the output of: printf("%d", 5/2);?',
                    'options': {'A': '2.5', 'B': '2', 'C': '3', 'D': 'Error'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which loop is guaranteed to execute at least once?',
                    'options': {'A': 'for loop', 'B': 'while loop', 'C': 'do-while loop', 'D': 'None'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the purpose of the free() function?',
                    'options': {'A': 'To deallocate memory', 'B': 'To allocate memory', 'C': 'To clear screen', 'D': 'To free variables'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which operator has the highest precedence in C?',
                    'options': {'A': '+', 'B': '*', 'C': '()', 'D': '='},
                    'correct': 'C',
                    'difficulty': 'Medium'
                }
            ],
            'C++': [
                {
                    'question': 'Which feature makes C++ different from C?',
                    'options': {'A': 'Pointers', 'B': 'Object-Oriented Programming', 'C': 'Functions', 'D': 'Arrays'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the correct way to declare a class in C++?',
                    'options': {'A': 'class MyClass {}', 'B': 'Class MyClass {}', 'C': 'new class MyClass', 'D': 'MyClass class {}'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which operator is used for dynamic memory allocation in C++?',
                    'options': {'A': 'malloc', 'B': 'alloc', 'C': 'new', 'D': 'create'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a constructor in C++?',
                    'options': {'A': 'A function that destroys objects', 'B': 'A function that initializes objects', 'C': 'A data type', 'D': 'A loop structure'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which access specifier is used by default in a C++ class?',
                    'options': {'A': 'public', 'B': 'private', 'C': 'protected', 'D': 'None'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is inheritance in C++?',
                    'options': {'A': 'Creating multiple objects', 'B': 'Deriving properties from a parent class', 'C': 'Hiding data', 'D': 'Function overloading'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which header file is required for cout and cin?',
                    'options': {'A': 'stdio.h', 'B': 'stdlib.h', 'C': 'iostream', 'D': 'string'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is polymorphism in C++?',
                    'options': {'A': 'Multiple forms of a function', 'B': 'Multiple inheritance', 'C': 'Multiple objects', 'D': 'Multiple files'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What does the virtual keyword do in C++?',
                    'options': {'A': 'Creates virtual memory', 'B': 'Enables runtime polymorphism', 'C': 'Makes variables virtual', 'D': 'Declares virtual classes'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which operator is used to delete dynamically allocated memory?',
                    'options': {'A': 'free', 'B': 'remove', 'C': 'delete', 'D': 'clear'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                }
            ],
            'C#': [
                {
                    'question': 'Which company developed C#?',
                    'options': {'A': 'Google', 'B': 'Microsoft', 'C': 'Apple', 'D': 'Oracle'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the base class of all classes in C#?',
                    'options': {'A': 'Base', 'B': 'System', 'C': 'Object', 'D': 'Class'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used to define a constant in C#?',
                    'options': {'A': 'constant', 'B': 'const', 'C': 'final', 'D': 'static'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the purpose of the using keyword in C#?',
                    'options': {'A': 'To import namespaces', 'B': 'To declare variables', 'C': 'To create functions', 'D': 'To end programs'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which collection automatically grows in C#?',
                    'options': {'A': 'Array', 'B': 'List', 'C': 'String', 'D': 'Int'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does LINQ stand for in C#?',
                    'options': {'A': 'Language Integrated Query', 'B': 'Linear Query', 'C': 'Link Query', 'D': 'List Query'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used for inheritance in C#?',
                    'options': {'A': 'extends', 'B': ':', 'C': 'inherits', 'D': 'derives'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the default access modifier for class members in C#?',
                    'options': {'A': 'public', 'B': 'private', 'C': 'protected', 'D': 'internal'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which method is called when an object is destroyed in C#?',
                    'options': {'A': 'Destructor', 'B': 'Finalize', 'C': 'Dispose', 'D': 'Delete'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is a delegate in C#?',
                    'options': {'A': 'A type that represents references to methods', 'B': 'A variable type', 'C': 'A class modifier', 'D': 'A loop structure'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'JavaScript': [
                {
                    'question': 'Which keyword is used to declare a variable in JavaScript?',
                    'options': {'A': 'var', 'B': 'let', 'C': 'const', 'D': 'All of the above'},
                    'correct': 'D',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the output of: typeof null?',
                    'options': {'A': 'null', 'B': 'undefined', 'C': 'object', 'D': 'number'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which method is used to parse a string to an integer?',
                    'options': {'A': 'parseInt()', 'B': 'parseInteger()', 'C': 'toInt()', 'D': 'stringToInt()'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does DOM stand for?',
                    'options': {'A': 'Document Object Model', 'B': 'Data Object Model', 'C': 'Document Oriented Model', 'D': 'Display Object Model'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which symbol is used for single-line comments in JavaScript?',
                    'options': {'A': '//', 'B': '#', 'C': '/* */', 'D': '--'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a closure in JavaScript?',
                    'options': {'A': 'A function inside another function', 'B': 'A way to close the browser', 'C': 'A loop structure', 'D': 'A variable type'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which method adds an element to the end of an array?',
                    'options': {'A': 'add()', 'B': 'append()', 'C': 'push()', 'D': 'insert()'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the difference between == and ===?',
                    'options': {'A': 'No difference', 'B': '=== checks type and value', 'C': '== is faster', 'D': '=== is deprecated'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used to define a function in JavaScript?',
                    'options': {'A': 'func', 'B': 'function', 'C': 'def', 'D': 'method'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does JSON stand for?',
                    'options': {'A': 'JavaScript Object Notation', 'B': 'Java Standard Object Notation', 'C': 'JavaScript Online Notation', 'D': 'Java Syntax Object Network'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                }
            ],
            'PHP': [
                {
                    'question': 'What does PHP stand for?',
                    'options': {'A': 'Personal Home Page', 'B': 'PHP: Hypertext Preprocessor', 'C': 'Private Hosting Platform', 'D': 'Programming Hypertext Page'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which symbol is used to start a PHP variable?',
                    'options': {'A': '@', 'B': '#', 'C': '$', 'D': '%'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'How do you write "Hello World" in PHP?',
                    'options': {'A': 'print("Hello World");', 'B': 'echo "Hello World";', 'C': 'document.write("Hello World");', 'D': 'printf("Hello World");'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which function is used to connect to a MySQL database in PHP?',
                    'options': {'A': 'mysql_connect()', 'B': 'mysqli_connect()', 'C': 'db_connect()', 'D': 'connect_mysql()'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the correct way to create a function in PHP?',
                    'options': {'A': 'function myFunction()', 'B': 'create myFunction()', 'C': 'new function myFunction()', 'D': 'def myFunction()'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which superglobal is used to collect form data in PHP?',
                    'options': {'A': '$FORM', 'B': '$POST', 'C': '$_POST', 'D': '$DATA'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the purpose of the isset() function?',
                    'options': {'A': 'To check if a variable is set', 'B': 'To set a variable', 'C': 'To delete a variable', 'D': 'To reset a variable'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which operator is used for string concatenation in PHP?',
                    'options': {'A': '+', 'B': '.', 'C': '&', 'D': '||'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does the die() function do?',
                    'options': {'A': 'Stops script execution', 'B': 'Deletes a variable', 'C': 'Creates an error', 'D': 'Closes database connection'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which function is used to include a file in PHP?',
                    'options': {'A': 'import', 'B': 'require', 'C': 'include', 'D': 'Both B and C'},
                    'correct': 'D',
                    'difficulty': 'Medium'
                }
            ],
            'Python': [
                {
                    'question': 'What is the output of: print(type([]))?',
                    'options': {'A': "<class 'list'>", 'B': "<class 'array'>", 'C': "<class 'tuple'>", 'D': "<class 'dict'>"},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which keyword is used to create a function in Python?',
                    'options': {'A': 'function', 'B': 'def', 'C': 'func', 'D': 'define'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does the len() function do?',
                    'options': {'A': 'Returns the length of an object', 'B': 'Converts to integer', 'C': 'Creates a list', 'D': 'Deletes an object'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which of the following is a mutable data type in Python?',
                    'options': {'A': 'tuple', 'B': 'string', 'C': 'list', 'D': 'int'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the correct way to create a dictionary in Python?',
                    'options': {'A': "{'key': 'value'}", 'B': "['key': 'value']", 'C': "('key': 'value')", 'D': "<'key': 'value'>"},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which method is used to add an element to the end of a list?',
                    'options': {'A': 'add()', 'B': 'append()', 'C': 'insert()', 'D': 'extend()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the output of: print(2 ** 3)?',
                    'options': {'A': '6', 'B': '8', 'C': '9', 'D': '5'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which of the following is used for single-line comments in Python?',
                    'options': {'A': '//', 'B': '/* */', 'C': '#', 'D': '<!-- -->'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the correct file extension for Python files?',
                    'options': {'A': '.py', 'B': '.python', 'C': '.pt', 'D': '.pyt'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which operator is used for floor division in Python?',
                    'options': {'A': '/', 'B': '//', 'C': '%', 'D': '**'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'Java': [
                {
                    'question': 'Which of the following is not a primitive data type in Java?',
                    'options': {'A': 'int', 'B': 'float', 'C': 'String', 'D': 'boolean'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the entry point of a Java program?',
                    'options': {'A': 'start()', 'B': 'main()', 'C': 'init()', 'D': 'run()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which keyword is used to inherit a class in Java?',
                    'options': {'A': 'inherits', 'B': 'implements', 'C': 'extends', 'D': 'derives'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the default value of a boolean variable in Java?',
                    'options': {'A': 'true', 'B': 'false', 'C': '0', 'D': 'null'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which access modifier makes a member accessible only within its own class?',
                    'options': {'A': 'public', 'B': 'private', 'C': 'protected', 'D': 'default'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the size of an int in Java?',
                    'options': {'A': '8 bits', 'B': '16 bits', 'C': '32 bits', 'D': '64 bits'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which exception is thrown when dividing by zero in Java?',
                    'options': {'A': 'NullPointerException', 'B': 'ArithmeticException', 'C': 'NumberFormatException', 'D': 'DivideByZeroException'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What does JVM stand for?',
                    'options': {'A': 'Java Virtual Machine', 'B': 'Java Variable Method', 'C': 'Java Visual Monitor', 'D': 'Java Version Manager'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which keyword is used to create an object in Java?',
                    'options': {'A': 'create', 'B': 'new', 'C': 'object', 'D': 'instance'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which collection class allows you to grow or shrink its size?',
                    'options': {'A': 'Array', 'B': 'ArrayList', 'C': 'String', 'D': 'Map'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'SQL': [
                {
                    'question': 'Which SQL statement is used to extract data from a database?',
                    'options': {'A': 'GET', 'B': 'EXTRACT', 'C': 'SELECT', 'D': 'OPEN'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which SQL keyword is used to sort the result-set?',
                    'options': {'A': 'SORT', 'B': 'ORDER BY', 'C': 'SORT BY', 'D': 'ORDER'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which SQL statement is used to update data in a database?',
                    'options': {'A': 'MODIFY', 'B': 'SAVE', 'C': 'UPDATE', 'D': 'EDIT'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which SQL statement is used to delete data from a database?',
                    'options': {'A': 'REMOVE', 'B': 'DELETE', 'C': 'DROP', 'D': 'ERASE'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which SQL statement is used to insert new data in a database?',
                    'options': {'A': 'ADD', 'B': 'INSERT INTO', 'C': 'CREATE', 'D': 'PUT'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which SQL clause is used to filter records?',
                    'options': {'A': 'FILTER', 'B': 'WHERE', 'C': 'HAVING', 'D': 'WHEN'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does DISTINCT keyword do in SQL?',
                    'options': {'A': 'Removes duplicate values', 'B': 'Sorts data', 'C': 'Filters nulls', 'D': 'Joins tables'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which SQL function returns the number of rows?',
                    'options': {'A': 'NUMBER()', 'B': 'COUNT()', 'C': 'SUM()', 'D': 'TOTAL()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which JOIN returns all rows from both tables?',
                    'options': {'A': 'INNER JOIN', 'B': 'LEFT JOIN', 'C': 'FULL OUTER JOIN', 'D': 'CROSS JOIN'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which SQL keyword is used to create a new table?',
                    'options': {'A': 'CREATE TABLE', 'B': 'NEW TABLE', 'C': 'MAKE TABLE', 'D': 'ADD TABLE'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                }
            ],
            'Go': [
                {
                    'question': 'Which company created the Go programming language?',
                    'options': {'A': 'Microsoft', 'B': 'Google', 'C': 'Apple', 'D': 'Facebook'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the file extension for Go source files?',
                    'options': {'A': '.go', 'B': '.golang', 'C': '.g', 'D': '.gol'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which keyword is used to declare a variable in Go?',
                    'options': {'A': 'var', 'B': 'let', 'C': 'variable', 'D': 'def'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does the := operator do in Go?',
                    'options': {'A': 'Assignment only', 'B': 'Comparison', 'C': 'Short variable declaration', 'D': 'Type conversion'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used to define a function in Go?',
                    'options': {'A': 'function', 'B': 'func', 'C': 'def', 'D': 'fn'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a goroutine in Go?',
                    'options': {'A': 'A lightweight thread', 'B': 'A data structure', 'C': 'A package', 'D': 'A variable type'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used to start a goroutine?',
                    'options': {'A': 'start', 'B': 'go', 'C': 'async', 'D': 'thread'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a channel in Go used for?',
                    'options': {'A': 'Communication between goroutines', 'B': 'File operations', 'C': 'Network connections', 'D': 'Memory management'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'How do you import a package in Go?',
                    'options': {'A': 'using package', 'B': 'import "package"', 'C': 'require package', 'D': 'include package'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does the defer keyword do in Go?',
                    'options': {'A': 'Delays function execution until surrounding function returns', 'B': 'Creates a delay', 'C': 'Cancels execution', 'D': 'Defines a function'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'Kotlin': [
                {
                    'question': 'Which company developed Kotlin?',
                    'options': {'A': 'Google', 'B': 'JetBrains', 'C': 'Oracle', 'D': 'Microsoft'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Kotlin is 100% interoperable with which language?',
                    'options': {'A': 'Python', 'B': 'C++', 'C': 'Java', 'D': 'JavaScript'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which keyword is used to declare a variable that cannot be reassigned?',
                    'options': {'A': 'var', 'B': 'val', 'C': 'const', 'D': 'final'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the purpose of the ?: operator in Kotlin?',
                    'options': {'A': 'Elvis operator for null safety', 'B': 'Ternary operator', 'C': 'Division', 'D': 'Comparison'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'How do you declare a function in Kotlin?',
                    'options': {'A': 'function name()', 'B': 'fun name()', 'C': 'def name()', 'D': 'func name()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does the !! operator do in Kotlin?',
                    'options': {'A': 'Logical NOT', 'B': 'Non-null assertion', 'C': 'Factorial', 'D': 'Comparison'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used for null safety checking in Kotlin?',
                    'options': {'A': 'null', 'B': '?', 'C': 'safe', 'D': 'check'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a data class in Kotlin?',
                    'options': {'A': 'A class that holds data with auto-generated functions', 'B': 'A class for database operations', 'C': 'A class with only static members', 'D': 'An abstract class'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used to create an extension function?',
                    'options': {'A': 'extend', 'B': 'extension', 'C': 'fun ClassName.', 'D': 'add'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the main entry point of a Kotlin application?',
                    'options': {'A': 'start()', 'B': 'main()', 'C': 'run()', 'D': 'execute()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                }
            ],
            'Swift': [
                {
                    'question': 'Which company developed Swift?',
                    'options': {'A': 'Google', 'B': 'Microsoft', 'C': 'Apple', 'D': 'Facebook'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the file extension for Swift files?',
                    'options': {'A': '.sw', 'B': '.swift', 'C': '.swf', 'D': '.s'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which keyword is used to declare a constant in Swift?',
                    'options': {'A': 'const', 'B': 'let', 'C': 'var', 'D': 'final'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is an optional in Swift?',
                    'options': {'A': 'A variable that can hold nil', 'B': 'An optional parameter', 'C': 'A feature you can enable', 'D': 'A loop type'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which symbol is used to unwrap an optional safely?',
                    'options': {'A': '!', 'B': '?', 'C': 'Both A and B', 'D': '*'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'How do you declare a function in Swift?',
                    'options': {'A': 'function name()', 'B': 'func name()', 'C': 'def name()', 'D': 'fn name()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a tuple in Swift?',
                    'options': {'A': 'A group of values', 'B': 'A loop structure', 'C': 'A data type', 'D': 'A function type'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which keyword is used for type casting in Swift?',
                    'options': {'A': 'cast', 'B': 'as', 'C': 'convert', 'D': 'to'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is a closure in Swift?',
                    'options': {'A': 'A self-contained block of functionality', 'B': 'A class method', 'C': 'A variable type', 'D': 'A loop'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used for inheritance in Swift?',
                    'options': {'A': 'extends', 'B': ':', 'C': 'inherits', 'D': 'derives'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                }
            ],
            'Rust': [
                {
                    'question': 'What is Rust primarily known for?',
                    'options': {'A': 'Web development', 'B': 'Memory safety without garbage collection', 'C': 'Mobile apps', 'D': 'Database management'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which keyword is used to declare a variable in Rust?',
                    'options': {'A': 'var', 'B': 'let', 'C': 'const', 'D': 'variable'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'How do you make a variable mutable in Rust?',
                    'options': {'A': 'var x', 'B': 'mutable x', 'C': 'let mut x', 'D': 'let var x'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the purpose of the borrow checker in Rust?',
                    'options': {'A': 'To prevent memory leaks', 'B': 'To ensure memory safety at compile time', 'C': 'To manage files', 'D': 'To handle errors'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which symbol is used to create a reference in Rust?',
                    'options': {'A': '*', 'B': '&', 'C': '#', 'D': '@'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a trait in Rust?',
                    'options': {'A': 'A way to define shared behavior', 'B': 'A data structure', 'C': 'A variable type', 'D': 'A loop construct'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which keyword is used to define a function in Rust?',
                    'options': {'A': 'function', 'B': 'fn', 'C': 'func', 'D': 'def'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the Result type used for in Rust?',
                    'options': {'A': 'Error handling', 'B': 'Mathematical operations', 'C': 'String operations', 'D': 'Memory allocation'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which macro is used for printing in Rust?',
                    'options': {'A': 'print!()', 'B': 'println!()', 'C': 'console!()', 'D': 'output!()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is ownership in Rust?',
                    'options': {'A': 'A memory management concept', 'B': 'A class property', 'C': 'A package manager', 'D': 'A testing framework'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'HTML': [
                {
                    'question': 'What does HTML stand for?',
                    'options': {'A': 'HyperText Markup Language', 'B': 'Home Tool Markup Language', 'C': 'Hyperlinks and Text Markup Language', 'D': 'Hyper Tool Markup Language'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which tag is used to create a hyperlink?',
                    'options': {'A': '<link>', 'B': '<a>', 'C': '<href>', 'D': '<url>'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which HTML element is used for the largest heading?',
                    'options': {'A': '<h6>', 'B': '<heading>', 'C': '<h1>', 'D': '<head>'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which attribute is used to provide alternative text for an image?',
                    'options': {'A': 'title', 'B': 'alt', 'C': 'text', 'D': 'desc'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which HTML tag is used to define an internal style sheet?',
                    'options': {'A': '<css>', 'B': '<script>', 'C': '<style>', 'D': '<stylesheet>'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which input type defines a slider control?',
                    'options': {'A': 'slider', 'B': 'range', 'C': 'controls', 'D': 'scroll'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which tag is used to create an ordered list?',
                    'options': {'A': '<ul>', 'B': '<ol>', 'C': '<li>', 'D': '<list>'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the correct HTML element for inserting a line break?',
                    'options': {'A': '<break>', 'B': '<lb>', 'C': '<br>', 'D': '<newline>'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which attribute specifies a unique id for an HTML element?',
                    'options': {'A': 'class', 'B': 'id', 'C': 'name', 'D': 'key'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which HTML5 element is used to play video files?',
                    'options': {'A': '<movie>', 'B': '<media>', 'C': '<video>', 'D': '<player>'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                }
            ],
            'CSS': [
                {
                    'question': 'What does CSS stand for?',
                    'options': {'A': 'Cascading Style Sheets', 'B': 'Computer Style Sheets', 'C': 'Creative Style Sheets', 'D': 'Colorful Style Sheets'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which property is used to change the background color?',
                    'options': {'A': 'color', 'B': 'bgcolor', 'C': 'background-color', 'D': 'bg-color'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'How do you select an element with id "header"?',
                    'options': {'A': '.header', 'B': '#header', 'C': '*header', 'D': 'header'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which property is used to change text color?',
                    'options': {'A': 'text-color', 'B': 'font-color', 'C': 'color', 'D': 'foreground-color'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'How do you make text bold in CSS?',
                    'options': {'A': 'font-weight: bold;', 'B': 'text-style: bold;', 'C': 'font: bold;', 'D': 'text-weight: bold;'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which property controls the text size?',
                    'options': {'A': 'text-size', 'B': 'font-size', 'C': 'text-style', 'D': 'font-style'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the correct CSS syntax for making all <p> elements bold?',
                    'options': {'A': 'p {text-size: bold;}', 'B': '<p style="font-size:bold;">', 'C': 'p {font-weight: bold;}', 'D': 'p {text-weight: bold;}'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which CSS property is used to change the text alignment?',
                    'options': {'A': 'text-align', 'B': 'align-text', 'C': 'text-alignment', 'D': 'alignment'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the default value of the position property?',
                    'options': {'A': 'relative', 'B': 'fixed', 'C': 'absolute', 'D': 'static'},
                    'correct': 'D',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which property is used to create space between the element border and content?',
                    'options': {'A': 'margin', 'B': 'padding', 'C': 'spacing', 'D': 'border-spacing'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'React.js': [
                {
                    'question': 'React is a _____ library',
                    'options': {'A': 'Server-side', 'B': 'JavaScript', 'C': 'Database', 'D': 'Backend'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which method is used to create a React component?',
                    'options': {'A': 'React.createComponent()', 'B': 'React.component()', 'C': 'class or function', 'D': 'React.makeComponent()'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is JSX in React?',
                    'options': {'A': 'JavaScript XML', 'B': 'Java Syntax Extension', 'C': 'JSON Extension', 'D': 'JavaScript Extra'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which hook is used to manage state in functional components?',
                    'options': {'A': 'useEffect', 'B': 'useState', 'C': 'useContext', 'D': 'useReducer'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does the useEffect hook do?',
                    'options': {'A': 'Manages state', 'B': 'Handles side effects', 'C': 'Creates components', 'D': 'Defines styles'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'How do you pass data from parent to child component?',
                    'options': {'A': 'State', 'B': 'Props', 'C': 'Context', 'D': 'Redux'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the virtual DOM?',
                    'options': {'A': 'A lightweight copy of the actual DOM', 'B': 'A database', 'C': 'A server', 'D': 'A framework'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which method is called when a component is first rendered?',
                    'options': {'A': 'componentWillMount', 'B': 'componentDidMount', 'C': 'render', 'D': 'constructor'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the correct way to update state?',
                    'options': {'A': 'this.state = value', 'B': 'setState(value)', 'C': 'updateState(value)', 'D': 'changeState(value)'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command creates a new React app?',
                    'options': {'A': 'npm create react-app', 'B': 'create-react-app', 'C': 'npx create-react-app', 'D': 'react new app'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                }
            ],
            'Angular': [
                {
                    'question': 'Angular is developed and maintained by?',
                    'options': {'A': 'Facebook', 'B': 'Google', 'C': 'Microsoft', 'D': 'Apple'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What language is Angular written in?',
                    'options': {'A': 'JavaScript', 'B': 'Python', 'C': 'TypeScript', 'D': 'Java'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a component in Angular?',
                    'options': {'A': 'A building block of Angular applications', 'B': 'A database', 'C': 'A server', 'D': 'A file type'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which decorator is used to define a component?',
                    'options': {'A': '@Module', 'B': '@Component', 'C': '@Directive', 'D': '@Injectable'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is data binding in Angular?',
                    'options': {'A': 'Connecting component and template', 'B': 'Connecting to database', 'C': 'Connecting to server', 'D': 'File binding'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which directive is used for conditional rendering?',
                    'options': {'A': '*ngFor', 'B': '*ngIf', 'C': '*ngSwitch', 'D': '*ngShow'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a service in Angular?',
                    'options': {'A': 'A class with business logic', 'B': 'A component', 'C': 'A directive', 'D': 'A module'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which command creates a new Angular project?',
                    'options': {'A': 'npm new angular', 'B': 'ng new', 'C': 'angular create', 'D': 'ng create'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is dependency injection in Angular?',
                    'options': {'A': 'A design pattern for passing dependencies', 'B': 'A module', 'C': 'A component', 'D': 'A directive'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which file is the main entry point of an Angular app?',
                    'options': {'A': 'app.component.ts', 'B': 'main.ts', 'C': 'index.html', 'D': 'app.module.ts'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'Bootstrap': [
                {
                    'question': 'Bootstrap is a _____ framework',
                    'options': {'A': 'JavaScript', 'B': 'CSS', 'C': 'Python', 'D': 'Backend'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which class creates a responsive grid container?',
                    'options': {'A': '.grid', 'B': '.container', 'C': '.responsive', 'D': '.box'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'How many columns does Bootstrap grid system have?',
                    'options': {'A': '8', 'B': '10', 'C': '12', 'D': '16'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which class is used to create a large button?',
                    'options': {'A': '.btn-large', 'B': '.btn-lg', 'C': '.button-large', 'D': '.btn-big'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which class makes an image responsive?',
                    'options': {'A': '.img-responsive', 'B': '.img-fluid', 'C': '.responsive-image', 'D': '.image-responsive'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which class centers text horizontally?',
                    'options': {'A': '.center', 'B': '.text-center', 'C': '.align-center', 'D': '.center-text'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which class creates a navigation bar?',
                    'options': {'A': '.navigation', 'B': '.nav', 'C': '.navbar', 'D': '.menu'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the purpose of .row class?',
                    'options': {'A': 'Creates a horizontal group of columns', 'B': 'Creates a table row', 'C': 'Creates a line', 'D': 'Creates a border'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which class hides an element on small screens?',
                    'options': {'A': '.hide-sm', 'B': '.d-none d-md-block', 'C': '.hidden-sm', 'D': '.invisible-sm'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which JavaScript library does Bootstrap depend on?',
                    'options': {'A': 'React', 'B': 'Angular', 'C': 'jQuery (in v4) / None (in v5)', 'D': 'Vue'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                }
            ],
            'Node.js': [
                {
                    'question': 'Node.js is built on which JavaScript engine?',
                    'options': {'A': 'SpiderMonkey', 'B': 'V8', 'C': 'Chakra', 'D': 'JavaScriptCore'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command is used to install a package in Node.js?',
                    'options': {'A': 'node install', 'B': 'npm install', 'C': 'install npm', 'D': 'get package'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does npm stand for?',
                    'options': {'A': 'Node Package Manager', 'B': 'New Package Manager', 'C': 'Network Package Module', 'D': 'Node Program Manager'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which module is used to create a web server in Node.js?',
                    'options': {'A': 'fs', 'B': 'http', 'C': 'url', 'D': 'path'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Express.js?',
                    'options': {'A': 'A Node.js web application framework', 'B': 'A database', 'C': 'A testing tool', 'D': 'A package manager'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which method is used to read a file in Node.js?',
                    'options': {'A': 'fs.open()', 'B': 'fs.read()', 'C': 'fs.readFile()', 'D': 'fs.get()'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is middleware in Express.js?',
                    'options': {'A': 'Functions that execute between request and response', 'B': 'A database layer', 'C': 'A server', 'D': 'A template engine'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which file contains project metadata in Node.js?',
                    'options': {'A': 'index.js', 'B': 'package.json', 'C': 'node.json', 'D': 'config.js'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the purpose of the require() function?',
                    'options': {'A': 'To import modules', 'B': 'To define functions', 'C': 'To create servers', 'D': 'To export modules'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which method is used to send JSON response in Express?',
                    'options': {'A': 'res.send()', 'B': 'res.json()', 'C': 'res.write()', 'D': 'res.return()'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'Django': [
                {
                    'question': 'Django is a web framework for which language?',
                    'options': {'A': 'JavaScript', 'B': 'Python', 'C': 'Ruby', 'D': 'PHP'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does MVT stand for in Django?',
                    'options': {'A': 'Model View Template', 'B': 'Model View Type', 'C': 'Module View Template', 'D': 'Model Variable Template'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command creates a new Django project?',
                    'options': {'A': 'django create', 'B': 'django-admin startproject', 'C': 'python start django', 'D': 'create django'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the purpose of urls.py in Django?',
                    'options': {'A': 'URL routing configuration', 'B': 'Database settings', 'C': 'Template configuration', 'D': 'Static files'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which ORM does Django use by default?',
                    'options': {'A': 'SQLAlchemy', 'B': 'Django ORM', 'C': 'Peewee', 'D': 'Pony ORM'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What command runs Django development server?',
                    'options': {'A': 'django run', 'B': 'python manage.py runserver', 'C': 'start server', 'D': 'django start'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a Django model?',
                    'options': {'A': 'A Python class representing database table', 'B': 'A template', 'C': 'A view', 'D': 'A URL pattern'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which file contains Django project settings?',
                    'options': {'A': 'config.py', 'B': 'settings.py', 'C': 'setup.py', 'D': 'init.py'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Django migration?',
                    'options': {'A': 'Database schema version control', 'B': 'Moving files', 'C': 'User authentication', 'D': 'Template rendering'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which template engine does Django use?',
                    'options': {'A': 'Jinja2', 'B': 'Django Template Language', 'C': 'Mako', 'D': 'Handlebars'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'Flask': [
                {
                    'question': 'Flask is a _____ web framework',
                    'options': {'A': 'Full-stack', 'B': 'Micro', 'C': 'Heavy', 'D': 'Enterprise'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'How do you create a Flask application instance?',
                    'options': {'A': 'app = Flask()', 'B': 'app = Flask(__name__)', 'C': 'app = new Flask()', 'D': 'app = create_flask()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which decorator defines a route in Flask?',
                    'options': {'A': '@route', 'B': '@app.route', 'C': '@url', 'D': '@path'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the default port for Flask development server?',
                    'options': {'A': '8000', 'B': '3000', 'C': '5000', 'D': '8080'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which function renders HTML templates in Flask?',
                    'options': {'A': 'display()', 'B': 'render()', 'C': 'render_template()', 'D': 'show_template()'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Jinja2 in Flask?',
                    'options': {'A': 'A template engine', 'B': 'A database', 'C': 'A testing tool', 'D': 'A web server'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'How do you access form data in Flask?',
                    'options': {'A': 'request.form', 'B': 'form.data', 'C': 'get_form()', 'D': 'data.form'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which library is commonly used with Flask for database operations?',
                    'options': {'A': 'Flask-DB', 'B': 'Flask-SQLAlchemy', 'C': 'Flask-Database', 'D': 'Flask-ORM'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What does request.method return?',
                    'options': {'A': 'The HTTP method (GET, POST, etc.)', 'B': 'The URL', 'C': 'The form data', 'D': 'The response'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'How do you redirect to another route in Flask?',
                    'options': {'A': 'goto()', 'B': 'redirect(url_for())', 'C': 'move_to()', 'D': 'navigate()'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'Spring Boot': [
                {
                    'question': 'Spring Boot is a framework for which language?',
                    'options': {'A': 'Python', 'B': 'Java', 'C': 'JavaScript', 'D': 'C#'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the main advantage of Spring Boot?',
                    'options': {'A': 'Auto-configuration', 'B': 'Manual setup', 'C': 'Slower development', 'D': 'Complex configuration'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which annotation is used to mark a class as a Spring Boot application?',
                    'options': {'A': '@Application', 'B': '@SpringApplication', 'C': '@SpringBootApplication', 'D': '@Boot'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the default port for Spring Boot application?',
                    'options': {'A': '5000', 'B': '3000', 'C': '8080', 'D': '9000'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which file contains Spring Boot configuration?',
                    'options': {'A': 'config.properties', 'B': 'application.properties', 'C': 'settings.yml', 'D': 'boot.config'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What annotation is used to create REST endpoints?',
                    'options': {'A': '@Controller', 'B': '@RestController', 'C': '@Endpoint', 'D': '@API'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which annotation maps HTTP GET requests?',
                    'options': {'A': '@Get', 'B': '@RequestGet', 'C': '@GetMapping', 'D': '@HTTPGet'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Spring Boot Starter?',
                    'options': {'A': 'A dependency descriptor', 'B': 'A testing tool', 'C': 'A database', 'D': 'A web server'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which annotation is used for dependency injection?',
                    'options': {'A': '@Inject', 'B': '@Autowired', 'C': '@Dependency', 'D': '@Wire'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is Spring Boot Actuator used for?',
                    'options': {'A': 'Monitoring and managing application', 'B': 'Database operations', 'C': 'Testing', 'D': 'Deployment'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'MySQL': [
                {
                    'question': 'MySQL is a _____ database management system',
                    'options': {'A': 'NoSQL', 'B': 'Relational', 'C': 'Document', 'D': 'Graph'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command shows all databases in MySQL?',
                    'options': {'A': 'LIST DATABASES', 'B': 'SHOW DATABASES', 'C': 'GET DATABASES', 'D': 'DISPLAY DATABASES'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which storage engine is default in MySQL 5.5+?',
                    'options': {'A': 'MyISAM', 'B': 'InnoDB', 'C': 'Memory', 'D': 'CSV'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which clause is used to filter grouped results in MySQL?',
                    'options': {'A': 'WHERE', 'B': 'FILTER', 'C': 'HAVING', 'D': 'SELECT'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the default port for MySQL?',
                    'options': {'A': '3306', 'B': '5432', 'C': '27017', 'D': '1433'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which function returns the current date in MySQL?',
                    'options': {'A': 'NOW()', 'B': 'CURRENT_DATE()', 'C': 'TODAY()', 'D': 'GETDATE()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does AUTO_INCREMENT do in MySQL?',
                    'options': {'A': 'Automatically updates values', 'B': 'Generates unique sequential numbers', 'C': 'Sorts data', 'D': 'Creates backups'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which join returns all rows from both tables?',
                    'options': {'A': 'INNER JOIN', 'B': 'LEFT JOIN', 'C': 'RIGHT JOIN', 'D': 'FULL OUTER JOIN'},
                    'correct': 'D',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which command is used to modify table structure?',
                    'options': {'A': 'MODIFY TABLE', 'B': 'ALTER TABLE', 'C': 'CHANGE TABLE', 'D': 'UPDATE TABLE'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does the DISTINCT keyword do?',
                    'options': {'A': 'Removes duplicate rows', 'B': 'Sorts data', 'C': 'Filters data', 'D': 'Joins tables'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                }
            ],
            'PostgreSQL': [
                {
                    'question': 'PostgreSQL is also known as',
                    'options': {'A': 'MySQL', 'B': 'Postgres', 'C': 'Oracle', 'D': 'MariaDB'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the default port for PostgreSQL?',
                    'options': {'A': '3306', 'B': '5432', 'C': '1433', 'D': '27017'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which data type stores JSON in PostgreSQL?',
                    'options': {'A': 'TEXT', 'B': 'VARCHAR', 'C': 'JSONB', 'D': 'BLOB'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'PostgreSQL is an _____ database',
                    'options': {'A': 'Object-relational', 'B': 'NoSQL', 'C': 'Document', 'D': 'Key-value'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command lists all databases in PostgreSQL?',
                    'options': {'A': 'SHOW DATABASES', 'B': '\\l', 'C': 'LIST DB', 'D': 'GET DATABASES'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is a schema in PostgreSQL?',
                    'options': {'A': 'A table structure', 'B': 'A namespace for organizing objects', 'C': 'A database', 'D': 'A data type'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which PostgreSQL feature allows custom data types?',
                    'options': {'A': 'Stored procedures', 'B': 'Triggers', 'C': 'User-defined types', 'D': 'Views'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is MVCC in PostgreSQL?',
                    'options': {'A': 'Multi-Version Concurrency Control', 'B': 'Multiple View Control Center', 'C': 'Master Version Config', 'D': 'Multi-Value Cache'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which command connects to a database in psql?',
                    'options': {'A': 'USE database', 'B': '\\c database', 'C': 'CONNECT database', 'D': 'SELECT database'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the superuser in PostgreSQL by default?',
                    'options': {'A': 'root', 'B': 'admin', 'C': 'postgres', 'D': 'superuser'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                }
            ],
            'MongoDB': [
                {
                    'question': 'MongoDB is a _____ database',
                    'options': {'A': 'Relational', 'B': 'NoSQL', 'C': 'Graph', 'D': 'Hierarchical'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What format does MongoDB use to store data?',
                    'options': {'A': 'XML', 'B': 'CSV', 'C': 'BSON', 'D': 'JSON only'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the default port for MongoDB?',
                    'options': {'A': '27017', 'B': '3306', 'C': '5432', 'D': '8080'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'In MongoDB, a table is called a',
                    'options': {'A': 'Document', 'B': 'Collection', 'C': 'Field', 'D': 'Schema'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'In MongoDB, a row is called a',
                    'options': {'A': 'Record', 'B': 'Collection', 'C': 'Document', 'D': 'Field'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which method inserts a document in MongoDB?',
                    'options': {'A': 'add()', 'B': 'insert()', 'C': 'insertOne()', 'D': 'create()'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which method finds all documents in MongoDB?',
                    'options': {'A': 'findAll()', 'B': 'find()', 'C': 'getAll()', 'D': 'select()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is _id in MongoDB?',
                    'options': {'A': 'Primary key field', 'B': 'Foreign key', 'C': 'Index', 'D': 'Schema'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which MongoDB operation is used to group documents?',
                    'options': {'A': 'group()', 'B': 'aggregate()', 'C': 'combine()', 'D': 'merge()'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is a replica set in MongoDB?',
                    'options': {'A': 'A group of servers with data copies', 'B': 'A collection', 'C': 'A query', 'D': 'An index'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'Android Development': [
                {
                    'question': 'Which language is officially supported for Android development?',
                    'options': {'A': 'Swift', 'B': 'Kotlin', 'C': 'Ruby', 'D': 'PHP'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the main component for UI in Android?',
                    'options': {'A': 'Service', 'B': 'Activity', 'C': 'Broadcast Receiver', 'D': 'Content Provider'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which file contains app permissions in Android?',
                    'options': {'A': 'build.gradle', 'B': 'strings.xml', 'C': 'AndroidManifest.xml', 'D': 'config.xml'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is an Intent in Android?',
                    'options': {'A': 'A messaging object', 'B': 'A database', 'C': 'A UI component', 'D': 'A service'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which layout arranges children in a single column or row?',
                    'options': {'A': 'RelativeLayout', 'B': 'LinearLayout', 'C': 'FrameLayout', 'D': 'GridLayout'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the lifecycle method called when activity is first created?',
                    'options': {'A': 'onStart()', 'B': 'onCreate()', 'C': 'onResume()', 'D': 'onPause()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which method is used to find a view by its ID?',
                    'options': {'A': 'getView()', 'B': 'findView()', 'C': 'findViewById()', 'D': 'searchView()'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is RecyclerView used for?',
                    'options': {'A': 'Displaying large lists efficiently', 'B': 'Playing videos', 'C': 'Storing data', 'D': 'Making API calls'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which tool is the official Android IDE?',
                    'options': {'A': 'Eclipse', 'B': 'Android Studio', 'C': 'Visual Studio', 'D': 'IntelliJ'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is SharedPreferences used for?',
                    'options': {'A': 'Storing small amounts of data', 'B': 'Database operations', 'C': 'Network calls', 'D': 'UI design'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'iOS Development': [
                {
                    'question': 'Which language is used for iOS development?',
                    'options': {'A': 'Java', 'B': 'Swift', 'C': 'Python', 'D': 'Ruby'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the official IDE for iOS development?',
                    'options': {'A': 'Visual Studio', 'B': 'Android Studio', 'C': 'Xcode', 'D': 'Eclipse'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a UIViewController?',
                    'options': {'A': 'A data model', 'B': 'A view controller managing a screen', 'C': 'A database', 'D': 'A network manager'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is SwiftUI?',
                    'options': {'A': 'A declarative UI framework', 'B': 'A database', 'C': 'A testing tool', 'D': 'A version control'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a Storyboard in iOS?',
                    'options': {'A': 'A visual representation of UI flow', 'B': 'A testing framework', 'C': 'A database tool', 'D': 'A networking library'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is an IBOutlet?',
                    'options': {'A': 'A reference to a UI element', 'B': 'A function', 'C': 'A database connection', 'D': 'A network request'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is an IBAction?',
                    'options': {'A': 'A method triggered by UI events', 'B': 'A variable', 'C': 'A class', 'D': 'A protocol'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is CocoaPods?',
                    'options': {'A': 'A dependency manager for iOS', 'B': 'A UI framework', 'C': 'A database', 'D': 'A testing tool'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the App Store distribution platform?',
                    'options': {'A': 'Google Play', 'B': 'App Store Connect', 'C': 'Firebase', 'D': 'TestFlight only'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a UITableView?',
                    'options': {'A': 'A scrollable list of rows', 'B': 'A button', 'C': 'A text field', 'D': 'An image view'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                }
            ],
            'Flutter': [
                {
                    'question': 'Flutter uses which programming language?',
                    'options': {'A': 'JavaScript', 'B': 'Java', 'C': 'Dart', 'D': 'Python'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the main building block in Flutter?',
                    'options': {'A': 'Activity', 'B': 'Component', 'C': 'Widget', 'D': 'View'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which widget is used for a scrollable list?',
                    'options': {'A': 'Container', 'B': 'ListView', 'C': 'Column', 'D': 'Row'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a StatelessWidget?',
                    'options': {'A': 'A widget that never changes', 'B': 'A database', 'C': 'A service', 'D': 'A layout'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a StatefulWidget?',
                    'options': {'A': 'A widget with mutable state', 'B': 'A static widget', 'C': 'A database widget', 'D': 'A network widget'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which function is the entry point of a Flutter app?',
                    'options': {'A': 'start()', 'B': 'main()', 'C': 'run()', 'D': 'init()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is pubspec.yaml?',
                    'options': {'A': 'Project configuration file', 'B': 'A widget', 'C': 'A database', 'D': 'A layout file'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which widget arranges children horizontally?',
                    'options': {'A': 'Column', 'B': 'Row', 'C': 'Stack', 'D': 'ListView'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is hot reload in Flutter?',
                    'options': {'A': 'Instant UI updates without restart', 'B': 'Database refresh', 'C': 'App restart', 'D': 'Network retry'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which method is called when a StatefulWidget is created?',
                    'options': {'A': 'build()', 'B': 'initState()', 'C': 'dispose()', 'D': 'setState()'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'React Native': [
                {
                    'question': 'React Native is developed by',
                    'options': {'A': 'Google', 'B': 'Facebook (Meta)', 'C': 'Microsoft', 'D': 'Apple'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which language is primarily used in React Native?',
                    'options': {'A': 'Python', 'B': 'Java', 'C': 'JavaScript/TypeScript', 'D': 'Swift'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the equivalent of <div> in React Native?',
                    'options': {'A': '<Container>', 'B': '<View>', 'C': '<Layout>', 'D': '<Div>'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which component is used to display text?',
                    'options': {'A': '<Label>', 'B': '<Span>', 'C': '<Text>', 'D': '<Paragraph>'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'How do you create a scrollable list in React Native?',
                    'options': {'A': 'ScrollView', 'B': 'ListView', 'C': 'FlatList', 'D': 'Both A and C'},
                    'correct': 'D',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the command to create a new React Native project?',
                    'options': {'A': 'create-react-native', 'B': 'npx react-native init', 'C': 'npm create react-native', 'D': 'react-native start'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which hook is used for state management?',
                    'options': {'A': 'useEffect', 'B': 'useState', 'C': 'useContext', 'D': 'useReducer'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is StyleSheet.create() used for?',
                    'options': {'A': 'Creating optimized styles', 'B': 'Database queries', 'C': 'Network requests', 'D': 'Navigation'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which library is commonly used for navigation?',
                    'options': {'A': 'React Router', 'B': 'React Navigation', 'C': 'Navigate', 'D': 'NavBar'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What does Expo provide in React Native?',
                    'options': {'A': 'A development toolkit and platform', 'B': 'A database', 'C': 'A testing framework', 'D': 'A deployment server'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'AWS': [
                {
                    'question': 'What does AWS stand for?',
                    'options': {'A': 'Amazon Web Services', 'B': 'Automated Web System', 'C': 'Advanced Web Server', 'D': 'Amazon World Service'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which AWS service provides virtual servers?',
                    'options': {'A': 'S3', 'B': 'EC2', 'C': 'Lambda', 'D': 'RDS'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Amazon S3 used for?',
                    'options': {'A': 'Computing', 'B': 'Object storage', 'C': 'Database', 'D': 'Networking'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which service is serverless compute?',
                    'options': {'A': 'EC2', 'B': 'Lambda', 'C': 'RDS', 'D': 'S3'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Amazon RDS?',
                    'options': {'A': 'Relational Database Service', 'B': 'Real Data Storage', 'C': 'Resource Development System', 'D': 'Remote Desktop Service'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which AWS service manages user permissions?',
                    'options': {'A': 'S3', 'B': 'IAM', 'C': 'EC2', 'D': 'VPC'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Amazon VPC?',
                    'options': {'A': 'Virtual Private Cloud', 'B': 'Virtual Public Connection', 'C': 'Volume Processing Center', 'D': 'Virtual Protocol Config'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which service provides content delivery network?',
                    'options': {'A': 'S3', 'B': 'CloudFront', 'C': 'Route 53', 'D': 'EC2'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is Amazon EBS?',
                    'options': {'A': 'Elastic Block Storage', 'B': 'Elastic Backup Service', 'C': 'Enterprise Business System', 'D': 'External Boot Storage'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which AWS service is used for DNS?',
                    'options': {'A': 'CloudFront', 'B': 'Route 53', 'C': 'VPC', 'D': 'Direct Connect'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'Azure': [
                {
                    'question': 'Azure is a cloud platform by',
                    'options': {'A': 'Amazon', 'B': 'Google', 'C': 'Microsoft', 'D': 'IBM'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which service provides virtual machines in Azure?',
                    'options': {'A': 'Azure VMs', 'B': 'Azure Storage', 'C': 'Azure Functions', 'D': 'Azure SQL'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Azure Blob Storage used for?',
                    'options': {'A': 'Computing', 'B': 'Storing unstructured data', 'C': 'Networking', 'D': 'Authentication'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which Azure service is serverless compute?',
                    'options': {'A': 'Azure VMs', 'B': 'Azure Functions', 'C': 'Azure Storage', 'D': 'Azure SQL'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Azure Active Directory?',
                    'options': {'A': 'A database service', 'B': 'An identity and access management service', 'C': 'A storage service', 'D': 'A compute service'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which service hosts web apps in Azure?',
                    'options': {'A': 'Azure VMs', 'B': 'Azure App Service', 'C': 'Azure Storage', 'D': 'Azure SQL'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Azure Resource Group?',
                    'options': {'A': 'A container for Azure resources', 'B': 'A database', 'C': 'A virtual machine', 'D': 'A storage account'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which Azure service is for managed Kubernetes?',
                    'options': {'A': 'Azure VMs', 'B': 'AKS', 'C': 'Azure Functions', 'D': 'Azure Storage'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is Azure DevOps?',
                    'options': {'A': 'A CI/CD platform', 'B': 'A database', 'C': 'A storage service', 'D': 'A virtual machine'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which Azure service provides CDN?',
                    'options': {'A': 'Azure Storage', 'B': 'Azure CDN', 'C': 'Azure VMs', 'D': 'Azure SQL'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                }
            ],
            'Docker': [
                {
                    'question': 'What is Docker?',
                    'options': {'A': 'A virtualization platform', 'B': 'A containerization platform', 'C': 'A database', 'D': 'A programming language'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a Docker container?',
                    'options': {'A': 'A lightweight, standalone executable package', 'B': 'A virtual machine', 'C': 'A database', 'D': 'A programming language'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which file defines a Docker image?',
                    'options': {'A': 'docker.json', 'B': 'Dockerfile', 'C': 'container.yml', 'D': 'image.config'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command builds a Docker image?',
                    'options': {'A': 'docker create', 'B': 'docker build', 'C': 'docker make', 'D': 'docker compile'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command runs a Docker container?',
                    'options': {'A': 'docker start', 'B': 'docker execute', 'C': 'docker run', 'D': 'docker launch'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Docker Hub?',
                    'options': {'A': 'A container registry', 'B': 'A database', 'C': 'A programming IDE', 'D': 'A testing tool'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command lists running containers?',
                    'options': {'A': 'docker list', 'B': 'docker ps', 'C': 'docker show', 'D': 'docker containers'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Docker Compose?',
                    'options': {'A': 'A tool for multi-container applications', 'B': 'A database', 'C': 'A programming language', 'D': 'A testing framework'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which file is used by Docker Compose?',
                    'options': {'A': 'Dockerfile', 'B': 'docker-compose.yml', 'C': 'compose.json', 'D': 'config.yml'},
                    'correct': 'B',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What does the EXPOSE instruction do in Dockerfile?',
                    'options': {'A': 'Documents which port the container listens on', 'B': 'Opens a port', 'C': 'Closes a port', 'D': 'Deletes a port'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'Git': [
                {
                    'question': 'What is Git?',
                    'options': {'A': 'A programming language', 'B': 'A version control system', 'C': 'A database', 'D': 'A web framework'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command initializes a Git repository?',
                    'options': {'A': 'git start', 'B': 'git init', 'C': 'git create', 'D': 'git new'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command stages changes for commit?',
                    'options': {'A': 'git stage', 'B': 'git add', 'C': 'git save', 'D': 'git commit'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command saves staged changes?',
                    'options': {'A': 'git save', 'B': 'git push', 'C': 'git commit', 'D': 'git store'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command creates a new branch?',
                    'options': {'A': 'git new branch', 'B': 'git branch name', 'C': 'git create branch', 'D': 'git checkout -b name'},
                    'correct': 'D',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which command uploads commits to remote?',
                    'options': {'A': 'git upload', 'B': 'git push', 'C': 'git send', 'D': 'git deploy'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command downloads changes from remote?',
                    'options': {'A': 'git download', 'B': 'git pull', 'C': 'git fetch', 'D': 'Both B and C'},
                    'correct': 'D',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which command combines branches?',
                    'options': {'A': 'git combine', 'B': 'git merge', 'C': 'git join', 'D': 'git unite'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a Git repository?',
                    'options': {'A': 'A storage location for code and history', 'B': 'A database', 'C': 'A server', 'D': 'A file'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command shows commit history?',
                    'options': {'A': 'git history', 'B': 'git log', 'C': 'git show', 'D': 'git commits'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                }
            ],
            'Kubernetes': [
                {
                    'question': 'What is Kubernetes?',
                    'options': {'A': 'A container orchestration platform', 'B': 'A database', 'C': 'A programming language', 'D': 'A web server'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a Kubernetes Pod?',
                    'options': {'A': 'The smallest deployable unit', 'B': 'A database', 'C': 'A server', 'D': 'A network'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which command-line tool is used for Kubernetes?',
                    'options': {'A': 'docker', 'B': 'kubectl', 'C': 'kubelet', 'D': 'k8s'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a Kubernetes Service?',
                    'options': {'A': 'An abstraction for exposing pods', 'B': 'A database', 'C': 'A container', 'D': 'A server'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is a Kubernetes Deployment?',
                    'options': {'A': 'A controller for managing pod replicas', 'B': 'A database', 'C': 'A network', 'D': 'A storage'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is kubectl get pods used for?',
                    'options': {'A': 'Listing pods', 'B': 'Creating pods', 'C': 'Deleting pods', 'D': 'Updating pods'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a Kubernetes Namespace?',
                    'options': {'A': 'A way to organize resources', 'B': 'A container', 'C': 'A network', 'D': 'A storage'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which file format is commonly used for Kubernetes configs?',
                    'options': {'A': 'JSON only', 'B': 'YAML', 'C': 'XML', 'D': 'CSV'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a Kubernetes Node?',
                    'options': {'A': 'A worker machine', 'B': 'A container', 'C': 'A database', 'D': 'A network'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a Kubernetes Cluster?',
                    'options': {'A': 'A set of nodes running containerized apps', 'B': 'A single server', 'C': 'A database', 'D': 'A network'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                }
            ],
            'Selenium': [
                {
                    'question': 'Selenium is used for',
                    'options': {'A': 'Database testing', 'B': 'Web application testing', 'C': 'Mobile testing', 'D': 'API testing'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which language is NOT supported by Selenium?',
                    'options': {'A': 'Java', 'B': 'Python', 'C': 'COBOL', 'D': 'JavaScript'},
                    'correct': 'C',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Selenium WebDriver?',
                    'options': {'A': 'A browser automation tool', 'B': 'A database', 'C': 'A web server', 'D': 'A programming language'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which method is used to find an element by ID?',
                    'options': {'A': 'findElement(By.id())', 'B': 'getElementById()', 'C': 'find_by_id()', 'D': 'get_element()'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is Selenium Grid used for?',
                    'options': {'A': 'Parallel test execution', 'B': 'Database management', 'C': 'Code compilation', 'D': 'Server hosting'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which locator is fastest in Selenium?',
                    'options': {'A': 'XPath', 'B': 'CSS Selector', 'C': 'ID', 'D': 'Class Name'},
                    'correct': 'C',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is implicit wait in Selenium?',
                    'options': {'A': 'Global wait for all elements', 'B': 'Specific element wait', 'C': 'No wait', 'D': 'Conditional wait'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'Which method clicks an element?',
                    'options': {'A': 'element.tap()', 'B': 'element.click()', 'C': 'element.press()', 'D': 'element.select()'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a WebElement?',
                    'options': {'A': 'An HTML element representation', 'B': 'A database record', 'C': 'A file', 'D': 'A network request'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which assertion framework is commonly used with Selenium?',
                    'options': {'A': 'TestNG', 'B': 'MySQL', 'C': 'Apache', 'D': 'Nginx'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'Ethical Hacking': [
                {
                    'question': 'What is ethical hacking?',
                    'options': {'A': 'Authorized security testing', 'B': 'Unauthorized system access', 'C': 'Virus creation', 'D': 'Data theft'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is penetration testing?',
                    'options': {'A': 'Simulated cyber attack', 'B': 'Database backup', 'C': 'Code review', 'D': 'Network setup'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What does SQL injection target?',
                    'options': {'A': 'Database queries', 'B': 'Network protocols', 'C': 'File systems', 'D': 'Email servers'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is XSS?',
                    'options': {'A': 'Cross-Site Scripting', 'B': 'Extra Security System', 'C': 'XML Storage Service', 'D': 'Extended Server Setup'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is a firewall?',
                    'options': {'A': 'Network security system', 'B': 'Antivirus software', 'C': 'Database system', 'D': 'Web server'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is OWASP?',
                    'options': {'A': 'Open Web Application Security Project', 'B': 'Online Web Access Protocol', 'C': 'Open World App System', 'D': 'Operational Web Analysis'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is phishing?',
                    'options': {'A': 'Social engineering attack', 'B': 'Network protocol', 'C': 'Database query', 'D': 'Encryption method'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a DDoS attack?',
                    'options': {'A': 'Distributed Denial of Service', 'B': 'Data Download System', 'C': 'Database Design Service', 'D': 'Direct Development Server'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is encryption?',
                    'options': {'A': 'Converting data to secure format', 'B': 'Deleting data', 'C': 'Copying data', 'D': 'Compressing data'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a vulnerability assessment?',
                    'options': {'A': 'Identifying security weaknesses', 'B': 'Installing software', 'C': 'Creating backups', 'D': 'Writing code'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                }
            ],
            'Networking': [
                {
                    'question': 'What does IP stand for?',
                    'options': {'A': 'Internet Protocol', 'B': 'Internal Process', 'C': 'Input Port', 'D': 'Information Packet'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the OSI model?',
                    'options': {'A': 'A 7-layer network model', 'B': 'An operating system', 'C': 'A database', 'D': 'A programming language'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'Which protocol is used for web browsing?',
                    'options': {'A': 'FTP', 'B': 'HTTP/HTTPS', 'C': 'SMTP', 'D': 'SSH'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is TCP?',
                    'options': {'A': 'Transmission Control Protocol', 'B': 'Transfer Copy Protocol', 'C': 'Technical Communication Process', 'D': 'Terminal Control Program'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is UDP?',
                    'options': {'A': 'User Datagram Protocol', 'B': 'Universal Data Process', 'C': 'Uniform Download Protocol', 'D': 'Updated Data Packet'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is DNS?',
                    'options': {'A': 'Domain Name System', 'B': 'Data Network Service', 'C': 'Digital Name Server', 'D': 'Dynamic Network System'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a subnet mask?',
                    'options': {'A': 'Divides network into subnets', 'B': 'Encrypts data', 'C': 'Routes packets', 'D': 'Stores IP addresses'},
                    'correct': 'A',
                    'difficulty': 'Medium'
                },
                {
                    'question': 'What is the default port for HTTP?',
                    'options': {'A': '80', 'B': '443', 'C': '8080', 'D': '22'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is the default port for HTTPS?',
                    'options': {'A': '80', 'B': '443', 'C': '8080', 'D': '22'},
                    'correct': 'B',
                    'difficulty': 'Easy'
                },
                {
                    'question': 'What is a MAC address?',
                    'options': {'A': 'Media Access Control address', 'B': 'Machine Access Code', 'C': 'Main Application Control', 'D': 'Master Address Code'},
                    'correct': 'A',
                    'difficulty': 'Easy'
                }
            ]
        }
        
        for skill_name, questions in questions_data.items():
            # Get or create skill
            skill = Skill.query.filter_by(name=skill_name).first()
            if not skill:
                skill = Skill(name=skill_name, category='Technical')
                db.session.add(skill)
                db.session.flush()
            
            # Add questions
            for q_data in questions:
                # Check if question already exists
                existing = SkillQuizQuestion.query.filter_by(
                    skill_id=skill.id,
                    question_text=q_data['question']
                ).first()
                
                if not existing:
                    question = SkillQuizQuestion(
                        skill_id=skill.id,
                        question_text=q_data['question'],
                        option_a=q_data['options']['A'],
                        option_b=q_data['options']['B'],
                        option_c=q_data['options']['C'],
                        option_d=q_data['options']['D'],
                        correct_answer=q_data['correct'],
                        difficulty_level=q_data['difficulty']
                    )
                    db.session.add(question)
        
        db.session.commit()
        print(f"✅ Added quiz questions for {len(questions_data)} skills")

if __name__ == '__main__':
    add_sample_questions()
