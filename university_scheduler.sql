-- Create database (if it does not exist)
CREATE DATABASE IF NOT EXISTS university_scheduler
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;

USE university_scheduler;

-- =========================
-- Universities / Buildings / Rooms
-- =========================

CREATE TABLE universities (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  total_student_capacity INT,
  academic_year_start DATE,
  academic_year_end DATE,
  working_days VARCHAR(50),
  break_start TIME,
  break_end TIME
) ENGINE=InnoDB;

CREATE TABLE buildings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  university_id INT NOT NULL,
  name VARCHAR(255) NOT NULL,
  code VARCHAR(20) NOT NULL,
  floor_count INT,
  CONSTRAINT fk_buildings_university
    FOREIGN KEY (university_id) REFERENCES universities(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE rooms (
  id INT AUTO_INCREMENT PRIMARY KEY,
  building_id INT NOT NULL,
  room_number VARCHAR(50) NOT NULL,
  capacity INT NOT NULL,
  room_type ENUM('THEORY','LAB') NOT NULL,
  equipment VARCHAR(255),
  special_features VARCHAR(255),
  CONSTRAINT fk_rooms_building
    FOREIGN KEY (building_id) REFERENCES buildings(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- =========================
-- Academic Structure
-- =========================

CREATE TABLE departments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  university_id INT NOT NULL,
  name VARCHAR(255) NOT NULL,
  code VARCHAR(20) NOT NULL UNIQUE,
  head_of_department VARCHAR(255),
  total_faculty_count INT,
  CONSTRAINT fk_departments_university
    FOREIGN KEY (university_id) REFERENCES universities(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE programs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  department_id INT NOT NULL,
  name VARCHAR(255) NOT NULL,
  code VARCHAR(20) NOT NULL UNIQUE,
  duration_years INT,
  total_credits INT,
  CONSTRAINT fk_programs_department
    FOREIGN KEY (department_id) REFERENCES departments(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE batches (
  id INT AUTO_INCREMENT PRIMARY KEY,
  program_id INT NOT NULL,
  name VARCHAR(50) NOT NULL,  -- e.g. FA25, SP25
  year INT,
  total_students INT,
  section_count INT,
  CONSTRAINT fk_batches_program
    FOREIGN KEY (program_id) REFERENCES programs(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE sections (
  id INT AUTO_INCREMENT PRIMARY KEY,
  batch_id INT NOT NULL,
  name VARCHAR(10) NOT NULL,  -- A, B, C, ...
  student_count INT,
  coordinator VARCHAR(255),
  CONSTRAINT fk_sections_batch
    FOREIGN KEY (batch_id) REFERENCES batches(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE courses (
  id INT AUTO_INCREMENT PRIMARY KEY,
  program_id INT NOT NULL,
  code VARCHAR(50) NOT NULL,
  name VARCHAR(255) NOT NULL,
  credit_hours INT,
  course_type ENUM('THEORY','LAB') NOT NULL,
  semester INT,
  is_lab TINYINT(1) DEFAULT 0,
  CONSTRAINT fk_courses_program
    FOREIGN KEY (program_id) REFERENCES programs(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE teachers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  department_id INT NOT NULL,
  full_name VARCHAR(255) NOT NULL,
  employee_id VARCHAR(50) NOT NULL UNIQUE,
  email VARCHAR(255) NOT NULL UNIQUE,
  designation VARCHAR(100),
  qualifications VARCHAR(255),
  max_weekly_load INT,
  preferences_json TEXT,
  CONSTRAINT fk_teachers_department
    FOREIGN KEY (department_id) REFERENCES departments(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- =========================
-- Timetable & Exams
-- =========================

CREATE TABLE timetable_entries (
  id INT AUTO_INCREMENT PRIMARY KEY,
  section_id INT NOT NULL,
  course_id INT NOT NULL,
  teacher_id INT NOT NULL,
  room_id INT NOT NULL,
  day_of_week ENUM('MON','TUE','WED','THU','FRI','SAT') NOT NULL,
  start_time TIME NOT NULL,
  end_time TIME NOT NULL,
  is_lab TINYINT(1) DEFAULT 0,
  CONSTRAINT fk_tt_section
    FOREIGN KEY (section_id) REFERENCES sections(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_tt_course
    FOREIGN KEY (course_id) REFERENCES courses(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_tt_teacher
    FOREIGN KEY (teacher_id) REFERENCES teachers(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_tt_room
    FOREIGN KEY (room_id) REFERENCES rooms(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE exam_schedules (
  id INT AUTO_INCREMENT PRIMARY KEY,
  course_id INT NOT NULL,
  room_id INT NOT NULL,
  date DATE NOT NULL,
  start_time TIME NOT NULL,
  end_time TIME NOT NULL,
  exam_type ENUM('MID','FINAL','QUIZ','LAB') NOT NULL,
  invigilator_id INT NULL,
  CONSTRAINT fk_exam_course
    FOREIGN KEY (course_id) REFERENCES courses(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_exam_room
    FOREIGN KEY (room_id) REFERENCES rooms(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_exam_teacher
    FOREIGN KEY (invigilator_id) REFERENCES teachers(id)
    ON DELETE SET NULL
) ENGINE=InnoDB;

-- =========================
-- Users & Audit Logs
-- =========================

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(255) NOT NULL UNIQUE,
  username VARCHAR(100) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(20) NOT NULL,
  department_id INT NULL,
  teacher_id INT NULL,
  is_active TINYINT(1) DEFAULT 1,
  CONSTRAINT fk_users_department
    FOREIGN KEY (department_id) REFERENCES departments(id)
    ON DELETE SET NULL,
  CONSTRAINT fk_users_teacher
    FOREIGN KEY (teacher_id) REFERENCES teachers(id)
    ON DELETE SET NULL,
  CONSTRAINT ck_users_role CHECK (role IN ('ADMIN','VIEWER'))
) ENGINE=InnoDB;

CREATE TABLE audit_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  action VARCHAR(255) NOT NULL,
  entity_type VARCHAR(100),
  entity_id INT,
  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
  details TEXT,
  CONSTRAINT fk_audit_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- =========================
-- Students & Enrollments
-- =========================

CREATE TABLE students (
  id INT AUTO_INCREMENT PRIMARY KEY,
  registration_number VARCHAR(50) NOT NULL UNIQUE,
  full_name VARCHAR(255) NOT NULL,
  program_id INT NULL,
  batch_id INT NULL,
  current_semester INT,
  CONSTRAINT fk_students_program
    FOREIGN KEY (program_id) REFERENCES programs(id)
    ON DELETE SET NULL,
  CONSTRAINT fk_students_batch
    FOREIGN KEY (batch_id) REFERENCES batches(id)
    ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE student_enrollments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  course_id INT NOT NULL,
  section_id INT NULL,
  semester INT NOT NULL,
  enrollment_type ENUM('REGULAR','REPEAT','DROPPED_RETAKE') NOT NULL DEFAULT 'REGULAR',
  CONSTRAINT fk_enroll_student
    FOREIGN KEY (student_id) REFERENCES students(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_enroll_course
    FOREIGN KEY (course_id) REFERENCES courses(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_enroll_section
    FOREIGN KEY (section_id) REFERENCES sections(id)
    ON DELETE SET NULL
) ENGINE=InnoDB;
