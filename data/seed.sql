USE academic_planner;


INSERT INTO users (user_id, name, email, password_hash, role) VALUES
(1, 'Admin', 'admin@zewailcity.edu.eg', 'pbkdf2:sha256:1000000$FZ4OljTQk0LIDDNF$d39d7ec44128e94a700137a4ea35719727a45f0330fbe8dd2276c42cae2196ec', 'admin'),
(2, 'Nour Walid', 's-nour.hegab@zewailcity.edu.eg', 'pbkdf2:sha256:1000000$6GrxMTZfBT0DybHd$1ece319e43cd1db565a176529fe5ab958acfef409083591ac2e9b15b8dfabe99', 'student'),
(3, 'Malak Elsharkawy', 's-malak.elsharkawy@zewailcity.edu.eg', 'pbkdf2:sha256:1000000$WC69E6HgG3quQEps$3c48871640d6a49995b22ded5a16f5f61f7d5354ab4d2948c056647d8964214b', 'student'),
(4, 'Sara Hassan', 's-sara.mansour@zewailcity.edu.eg', 'pbkdf2:sha256:1000000$Jx22Tq0wMvrnTGBu$a43b9f5c1bf876ee8aeda5ada50121eff08245788b2a12ec0b94bde4cff80534', 'student');


INSERT INTO admins (admin_id) VALUES (1);


INSERT INTO advisors (advisor_id, name, email) VALUES
(1, 'Dr. Mohamed Sami Rakha', 'mrakha@zewailcity.edu.eg');


INSERT INTO students (student_id, advisor_id) VALUES
(2, 1),
(3, 1),
(4, 1);


INSERT INTO instructors (instructor_id, name, email, office_hours, office_location) VALUES
(1, 'Dr. Mayada Hadhoud', 'mhadhoud@zewailcity.edu.eg', 'Sun/Tue 12:00-14:00', 'F018-B4'),
(2, 'Dr. Ashraf Hendam', 'ahendam@zewailcity.edu.eg', 'Mon/Wed 12:00-14:00', 'F023-B1'),
(3, 'Dr. Mohamed Sami Rakha', 'mrakha@zewailcity.edu.eg', 'Sun/Wed 14:00-16:00', 'F007-B3'),
(4, 'Dr. Mohamed Fawzy', 'mfawzy@zewailcity.edu.eg', 'Tue/Thu 10:00-12:00', 'S002-C'),
(5, 'Dr. Ashraf Abdelwahed', 'aabdelwahed@zewailcity.edu.eg', 'Mon/Thu 12:00-14:00', 'S014-B1'),
(6, 'Dr. Hassan Darwish', 'hdarwish@zewailcity.edu.eg', 'Tue 14:00-16:00', 'F019-B2');


INSERT INTO courses (course_id, title, description, department, credit_hours, is_elective) VALUES
('CSAI 151', 'Object-Oriented Programming', 'Classes, inheritance, polymorphism, and OOP design.', 'CSAI', 3, FALSE),
('MATH 103', 'Calculus for Computational Sciences', 'Limits, differentiation, integration, and series.', 'Math and Basic Science', 3, FALSE),
('PHYS 103', 'Physics 1', 'Classical mechanics, kinematics, and thermodynamics.', 'Math and Basic Science', 3, FALSE),
('SCH 163', 'Sustainability, Social and Ethical Issues in Computing', 'Ethics, sustainability, and professional responsibility.', 'General Education', 2, TRUE),

('CSAI 201', 'Data Structures', 'Linear and non-linear data structures, trees, graphs, and complexity.', 'CSAI', 3, FALSE),
('CSAI 202', 'Introduction to Database Systems', 'Relational modeling, SQL, normalization, and transactions.', 'CSAI', 3, FALSE),
('CSAI 203', 'Introduction to Software Engineering', 'SDLC, SRS, UML modeling, MVC architecture, and testing.', 'CSAI', 3, FALSE),
('MATH 105', 'Probability and Statistics', 'Probability distributions, random variables, and statistical inference.', 'Math and Basic Science', 3, FALSE),
('PHYS 104', 'Physics 2', 'Electricity, magnetism, circuits, and electromagnetic waves.', 'Math and Basic Science', 3, FALSE),
('SCH 261', 'Engineering Project Management', 'Project planning, scheduling, budgeting, and risk management.', 'General Education', 2, TRUE);


INSERT INTO prerequisites (course_id, prereq_id, min_grade) VALUES
('CSAI 201', 'CSAI 151', 'C-'),
('CSAI 202', 'CSAI 151', 'C-'),
('CSAI 203', 'CSAI 151', 'C-'),
('MATH 105', 'MATH 103', 'C-'),
('PHYS 104', 'PHYS 103', 'C-'),
('SCH 261', 'SCH 163', 'C-');


INSERT INTO sections (section_id, course_id, instructor_id, capacity, enrolled_count, semester) VALUES
(101, 'CSAI 151', 1, 60, 0, 'Spring 2026'),
(102, 'MATH 103', 4, 60, 0, 'Fall 2025'),
(103, 'PHYS 103', 5, 60, 0, 'Spring 2026'),
(104, 'SCH 163', 6, 60, 0, 'Fall 2025'),

(1, 'CSAI 201', 1, 60, 18, 'Fall 2026'),
(2, 'CSAI 201', 1, 60, 24, 'Fall 2026'),

(3, 'CSAI 202', 2, 60, 30, 'Fall 2026'),
(4, 'CSAI 202', 2, 60, 15, 'Fall 2026'),

(5, 'CSAI 203', 3, 60, 22, 'Fall 2026'),
(6, 'CSAI 203', 3, 60, 60, 'Fall 2026'),

(7, 'MATH 105', 4, 60, 40, 'Fall 2026'),
(8, 'MATH 105', 4, 60, 35, 'Fall 2026'),
(9, 'MATH 105', 4, 60, 12, 'Fall 2026'),

(10, 'PHYS 104', 5, 60, 28, 'Fall 2026'),
(11, 'PHYS 104', 5, 60, 19, 'Fall 2026'),

(12, 'SCH 261', 6, 60, 45, 'Fall 2026'),
(13, 'SCH 261', 6, 60, 33, 'Fall 2026'),
(14, 'SCH 261', 6, 60, 50, 'Fall 2026');


INSERT INTO section_meetings (section_id, day, start_time, end_time, location) VALUES
(1, 'Sunday',    '10:00:00', '12:00:00', 'G019-B'),
(2, 'Tuesday',   '10:00:00', '12:00:00', 'G025-B'),

(3, 'Sunday',    '10:00:00', '12:00:00', 'G038-B'),
(4, 'Wednesday', '12:00:00', '14:00:00', 'G038-B'),

(5, 'Monday',    '10:00:00', '12:00:00', 'G019-B'),
(6, 'Wednesday', '10:00:00', '12:00:00', 'G019-B'),
(7, 'Sunday',    '12:00:00', '14:00:00', 'G019-B'),
(8, 'Tuesday',   '12:00:00', '14:00:00', 'G006-B'),
(9, 'Thursday',  '10:00:00', '12:00:00', 'G006-B'),

(10, 'Monday',   '12:00:00', '14:00:00', 'G025-B'),
(11, 'Thursday', '12:00:00', '14:00:00', 'G025-B'),

(12, 'Tuesday',  '14:00:00', '16:00:00', 'S006-F'),
(13, 'Thursday', '14:00:00', '16:00:00', 'S006-F'),
(14, 'Wednesday','16:00:00', '18:00:00', 'Online');


INSERT INTO enrollments (student_id, section_id, status, grade) VALUES
(2, 101, 'COMPLETED', 'A'),
(2, 102, 'COMPLETED', 'B+'),
(2, 103, 'COMPLETED', 'F'),
(2, 104, 'COMPLETED', 'C-'),

(3, 101, 'COMPLETED', 'B'),
(3, 102, 'COMPLETED', 'C+'),
(3, 103, 'COMPLETED', 'B-'),
(3, 104, 'COMPLETED', 'A'),

(4, 101, 'COMPLETED', 'B-'),
(4, 102, 'COMPLETED', 'B'),
(4, 103, 'COMPLETED', 'C+'),
(4, 104, 'COMPLETED', 'B+');