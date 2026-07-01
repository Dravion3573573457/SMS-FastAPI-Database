--
-- PostgreSQL database dump
--

-- Dumped from database version 17.5
-- Dumped by pg_dump version 17.5

-- Started on 2025-10-13 00:04:04

SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 4 (class 2615 OID 2200)
-- Name: public; Type: SCHEMA; Schema: -; Owner: pg_database_owner
--


ALTER SCHEMA public OWNER TO pg_database_owner;

--
-- TOC entry 5103 (class 0 OID 0)
-- Dependencies: 4
-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: pg_database_owner
--

COMMENT ON SCHEMA public IS 'standard public schema';


--
-- TOC entry 249 (class 1255 OID 25525)
-- Name: check_group_capacity(); Type: FUNCTION; Schema: public; Owner: postgres
--

CREATE FUNCTION public.check_group_capacity() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
DECLARE
    current_student_count INTEGER;
    max_students INTEGER;
BEGIN
    -- Получаем максимальное количество студентов в группе
    SELECT g.max_students INTO max_students
    FROM public."Group" g
    WHERE g.group_id = NEW.group_id;

    -- Считаем текущее количество студентов в группе
    SELECT COUNT(*) INTO current_student_count
    FROM public."user_group" ug
    WHERE ug.group_id = NEW.group_id;

    -- Проверяем, не превышает ли текущее количество лимит
    IF current_student_count > max_students THEN
        RAISE EXCEPTION 'Невозможно добавить пользователя: группа заполнена (max_students = %)', max_students;
    END IF;

    RETURN NEW;
END;
$$;


ALTER FUNCTION public.check_group_capacity() OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 217 (class 1259 OID 25526)
-- Name: Attendance; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Attendance" (
    attendance_id integer NOT NULL,
    student_id integer NOT NULL,
    lesson_id integer NOT NULL,
    status character varying(20) NOT NULL,
    comment character varying(100),
    CONSTRAINT "Attendance_status_check" CHECK (((status)::text = ANY (ARRAY[('присутствовал'::character varying)::text, ('отсутствовал'::character varying)::text, ('опоздал'::character varying)::text, ('уважительная причина'::character varying)::text])))
);


ALTER TABLE public."Attendance" OWNER TO postgres;

--
-- TOC entry 218 (class 1259 OID 25530)
-- Name: Attendance_attendance_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Attendance_attendance_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Attendance_attendance_id_seq" OWNER TO postgres;

--
-- TOC entry 5104 (class 0 OID 0)
-- Dependencies: 218
-- Name: Attendance_attendance_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Attendance_attendance_id_seq" OWNED BY public."Attendance".attendance_id;


--
-- TOC entry 219 (class 1259 OID 25531)
-- Name: Booking; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Booking" (
    booking_id integer NOT NULL,
    user_id integer NOT NULL,
    lesson_id integer NOT NULL,
    status character varying(255) NOT NULL
);


ALTER TABLE public."Booking" OWNER TO postgres;

--
-- TOC entry 220 (class 1259 OID 25534)
-- Name: Booking_booking_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Booking_booking_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Booking_booking_id_seq" OWNER TO postgres;

--
-- TOC entry 5105 (class 0 OID 0)
-- Dependencies: 220
-- Name: Booking_booking_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Booking_booking_id_seq" OWNED BY public."Booking".booking_id;


--
-- TOC entry 221 (class 1259 OID 25535)
-- Name: Course; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Course" (
    course_id integer NOT NULL,
    title character varying(255) NOT NULL,
    description character varying(255),
    status character varying(20) NOT NULL,
    duration character varying(50),
    price integer DEFAULT 0,
    lessons_per_week integer DEFAULT 1,
    CONSTRAINT "Course_lessons_per_week_check" CHECK ((lessons_per_week >= 0)),
    CONSTRAINT "Course_price_check" CHECK ((price >= 0)),
    CONSTRAINT course_status_check CHECK (((status)::text = ANY (ARRAY[('активен'::character varying)::text, ('в архиве'::character varying)::text])))
);


ALTER TABLE public."Course" OWNER TO postgres;

--
-- TOC entry 222 (class 1259 OID 25545)
-- Name: Course_course_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Course_course_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Course_course_id_seq" OWNER TO postgres;

--
-- TOC entry 5106 (class 0 OID 0)
-- Dependencies: 222
-- Name: Course_course_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Course_course_id_seq" OWNED BY public."Course".course_id;


--
-- TOC entry 223 (class 1259 OID 25546)
-- Name: Group; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Group" (
    group_id integer NOT NULL,
    title character varying(255) NOT NULL,
    max_students integer NOT NULL,
    status character varying(20) NOT NULL,
    course_id integer NOT NULL,
    CONSTRAINT group_status_check CHECK (((status)::text = ANY (ARRAY[('формируется'::character varying)::text, ('активна'::character varying)::text, ('в архиве'::character varying)::text])))
);


ALTER TABLE public."Group" OWNER TO postgres;

--
-- TOC entry 224 (class 1259 OID 25550)
-- Name: Group_group_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Group_group_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Group_group_id_seq" OWNER TO postgres;

--
-- TOC entry 5107 (class 0 OID 0)
-- Dependencies: 224
-- Name: Group_group_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Group_group_id_seq" OWNED BY public."Group".group_id;


--
-- TOC entry 225 (class 1259 OID 25551)
-- Name: Lesson; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Lesson" (
    lesson_id integer NOT NULL,
    status character varying(20) NOT NULL,
    teacher_id integer NOT NULL,
    schedule_id integer NOT NULL,
    "time" character varying(255),
    date character varying(255),
    CONSTRAINT lesson_status_check CHECK (((status)::text = ANY (ARRAY[('Запланировано'::character varying)::text, ('Проведено'::character varying)::text, ('Отменено'::character varying)::text])))
);


ALTER TABLE public."Lesson" OWNER TO postgres;

--
-- TOC entry 226 (class 1259 OID 25557)
-- Name: Lesson_lesson_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Lesson_lesson_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Lesson_lesson_id_seq" OWNER TO postgres;

--
-- TOC entry 5108 (class 0 OID 0)
-- Dependencies: 226
-- Name: Lesson_lesson_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Lesson_lesson_id_seq" OWNED BY public."Lesson".lesson_id;


--
-- TOC entry 227 (class 1259 OID 25558)
-- Name: ManagerCredential; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."ManagerCredential" (
    credential_id integer NOT NULL,
    user_id integer NOT NULL,
    password_hash text NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public."ManagerCredential" OWNER TO postgres;

--
-- TOC entry 228 (class 1259 OID 25565)
-- Name: ManagerCredential_credential_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."ManagerCredential_credential_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."ManagerCredential_credential_id_seq" OWNER TO postgres;

--
-- TOC entry 5109 (class 0 OID 0)
-- Dependencies: 228
-- Name: ManagerCredential_credential_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."ManagerCredential_credential_id_seq" OWNED BY public."ManagerCredential".credential_id;


--
-- TOC entry 229 (class 1259 OID 25566)
-- Name: ProofDocument; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."ProofDocument" (
    document_id integer NOT NULL,
    file_url character varying(255) NOT NULL,
    status character varying(20) NOT NULL,
    booking_id integer NOT NULL,
    CONSTRAINT proofdocument_status_check CHECK (((status)::text = ANY (ARRAY[('На рассмотрении'::character varying)::text, ('Одобрено'::character varying)::text, ('Отклонено'::character varying)::text])))
);


ALTER TABLE public."ProofDocument" OWNER TO postgres;

--
-- TOC entry 230 (class 1259 OID 25570)
-- Name: ProofDocument_document_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."ProofDocument_document_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."ProofDocument_document_id_seq" OWNER TO postgres;

--
-- TOC entry 5110 (class 0 OID 0)
-- Dependencies: 230
-- Name: ProofDocument_document_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."ProofDocument_document_id_seq" OWNED BY public."ProofDocument".document_id;


--
-- TOC entry 231 (class 1259 OID 25571)
-- Name: Role_role_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Role_role_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Role_role_id_seq" OWNER TO postgres;

--
-- TOC entry 232 (class 1259 OID 25572)
-- Name: Role; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Role" (
    role_id integer DEFAULT nextval('public."Role_role_id_seq"'::regclass) NOT NULL,
    name character varying(50) NOT NULL
);


ALTER TABLE public."Role" OWNER TO postgres;

--
-- TOC entry 233 (class 1259 OID 25576)
-- Name: Schedule; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Schedule" (
    schedule_id integer NOT NULL,
    day_of_week integer NOT NULL,
    lesson_type character varying(20) NOT NULL,
    teacher_id integer NOT NULL,
    group_id integer NOT NULL,
    start_time character varying(255) NOT NULL,
    CONSTRAINT schedule_lesson_type_check CHECK (((lesson_type)::text = ANY (ARRAY[('Основное'::character varying)::text, ('Резервное'::character varying)::text])))
);


ALTER TABLE public."Schedule" OWNER TO postgres;

--
-- TOC entry 234 (class 1259 OID 25580)
-- Name: Schedule_schedule_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Schedule_schedule_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Schedule_schedule_id_seq" OWNER TO postgres;

--
-- TOC entry 5111 (class 0 OID 0)
-- Dependencies: 234
-- Name: Schedule_schedule_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Schedule_schedule_id_seq" OWNED BY public."Schedule".schedule_id;


--
-- TOC entry 235 (class 1259 OID 25581)
-- Name: StudentBalance; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."StudentBalance" (
    balance_id integer NOT NULL,
    user_id integer NOT NULL,
    course_id integer NOT NULL,
    paid_until date,
    lessons_count integer DEFAULT 0 NOT NULL
);


ALTER TABLE public."StudentBalance" OWNER TO postgres;

--
-- TOC entry 236 (class 1259 OID 25585)
-- Name: StudentBalance_balance_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."StudentBalance_balance_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."StudentBalance_balance_id_seq" OWNER TO postgres;

--
-- TOC entry 5112 (class 0 OID 0)
-- Dependencies: 236
-- Name: StudentBalance_balance_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."StudentBalance_balance_id_seq" OWNED BY public."StudentBalance".balance_id;


--
-- TOC entry 237 (class 1259 OID 25586)
-- Name: StudentParent; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."StudentParent" (
    student_parent_id integer NOT NULL,
    student_id integer NOT NULL,
    parent_id integer NOT NULL,
    relationship_type character varying(50) DEFAULT 'родитель'::character varying,
    is_active character varying
);


ALTER TABLE public."StudentParent" OWNER TO postgres;

--
-- TOC entry 238 (class 1259 OID 25592)
-- Name: StudentParent_student_parent_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."StudentParent_student_parent_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."StudentParent_student_parent_id_seq" OWNER TO postgres;

--
-- TOC entry 5113 (class 0 OID 0)
-- Dependencies: 238
-- Name: StudentParent_student_parent_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."StudentParent_student_parent_id_seq" OWNED BY public."StudentParent".student_parent_id;


--
-- TOC entry 239 (class 1259 OID 25593)
-- Name: Task_task_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Task_task_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Task_task_id_seq" OWNER TO postgres;

--
-- TOC entry 240 (class 1259 OID 25594)
-- Name: Task; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Task" (
    task_id integer DEFAULT nextval('public."Task_task_id_seq"'::regclass) NOT NULL,
    task_type character varying(255) NOT NULL,
    status character varying(50) NOT NULL,
    telegram_message_id integer NOT NULL,
    related_entity_id integer NOT NULL,
    manager_id integer
);


ALTER TABLE public."Task" OWNER TO postgres;

--
-- TOC entry 241 (class 1259 OID 25598)
-- Name: TeacherGroup; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."TeacherGroup" (
    teacher_group_id integer NOT NULL,
    teacher_id integer NOT NULL,
    group_id integer NOT NULL,
    is_active character varying(50) DEFAULT 'активен'::character varying
);


ALTER TABLE public."TeacherGroup" OWNER TO postgres;

--
-- TOC entry 242 (class 1259 OID 25602)
-- Name: TeacherGroup_teacher_group_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."TeacherGroup_teacher_group_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."TeacherGroup_teacher_group_id_seq" OWNER TO postgres;

--
-- TOC entry 5114 (class 0 OID 0)
-- Dependencies: 242
-- Name: TeacherGroup_teacher_group_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."TeacherGroup_teacher_group_id_seq" OWNED BY public."TeacherGroup".teacher_group_id;


--
-- TOC entry 243 (class 1259 OID 25603)
-- Name: User; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."User" (
    user_id integer NOT NULL,
    first_name character varying(255) NOT NULL,
    second_name character varying(255) NOT NULL,
    last_name character varying(255) NOT NULL,
    email character varying(255),
    phone_number character varying(20),
    telegram_user_id bigint,
    telegram_username character varying(255),
    role_id integer
);


ALTER TABLE public."User" OWNER TO postgres;

--
-- TOC entry 244 (class 1259 OID 25608)
-- Name: User_user_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."User_user_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."User_user_id_seq" OWNER TO postgres;

--
-- TOC entry 5115 (class 0 OID 0)
-- Dependencies: 244
-- Name: User_user_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."User_user_id_seq" OWNED BY public."User".user_id;


--
-- TOC entry 245 (class 1259 OID 25609)
-- Name: bonuslog; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bonuslog (
    bonuslog_id integer NOT NULL,
    user_id integer NOT NULL,
    course_id integer NOT NULL,
    added_bonus integer NOT NULL,
    total_bonus integer NOT NULL,
    added_at timestamp without time zone DEFAULT now(),
    reason character varying(100) DEFAULT 'Еженедельное начисление'::character varying
);


ALTER TABLE public.bonuslog OWNER TO postgres;

--
-- TOC entry 246 (class 1259 OID 25614)
-- Name: bonuslog_bonuslog_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bonuslog_bonuslog_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bonuslog_bonuslog_id_seq OWNER TO postgres;

--
-- TOC entry 5116 (class 0 OID 0)
-- Dependencies: 246
-- Name: bonuslog_bonuslog_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bonuslog_bonuslog_id_seq OWNED BY public.bonuslog.bonuslog_id;


--
-- TOC entry 247 (class 1259 OID 25615)
-- Name: user_group; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.user_group (
    user_group_id integer NOT NULL,
    user_id integer NOT NULL,
    group_id integer NOT NULL
);


ALTER TABLE public.user_group OWNER TO postgres;

--
-- TOC entry 248 (class 1259 OID 25618)
-- Name: user_group_user_group_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.user_group_user_group_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.user_group_user_group_id_seq OWNER TO postgres;

--
-- TOC entry 5117 (class 0 OID 0)
-- Dependencies: 248
-- Name: user_group_user_group_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.user_group_user_group_id_seq OWNED BY public.user_group.user_group_id;


--
-- TOC entry 4818 (class 2604 OID 25871)
-- Name: Attendance attendance_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Attendance" ALTER COLUMN attendance_id SET DEFAULT nextval('public."Attendance_attendance_id_seq"'::regclass);


--
-- TOC entry 4819 (class 2604 OID 25872)
-- Name: Booking booking_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Booking" ALTER COLUMN booking_id SET DEFAULT nextval('public."Booking_booking_id_seq"'::regclass);


--
-- TOC entry 4820 (class 2604 OID 25873)
-- Name: Course course_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Course" ALTER COLUMN course_id SET DEFAULT nextval('public."Course_course_id_seq"'::regclass);


--
-- TOC entry 4823 (class 2604 OID 25874)
-- Name: Group group_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Group" ALTER COLUMN group_id SET DEFAULT nextval('public."Group_group_id_seq"'::regclass);


--
-- TOC entry 4824 (class 2604 OID 25875)
-- Name: Lesson lesson_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Lesson" ALTER COLUMN lesson_id SET DEFAULT nextval('public."Lesson_lesson_id_seq"'::regclass);


--
-- TOC entry 4825 (class 2604 OID 25876)
-- Name: ManagerCredential credential_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."ManagerCredential" ALTER COLUMN credential_id SET DEFAULT nextval('public."ManagerCredential_credential_id_seq"'::regclass);


--
-- TOC entry 4828 (class 2604 OID 25877)
-- Name: ProofDocument document_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."ProofDocument" ALTER COLUMN document_id SET DEFAULT nextval('public."ProofDocument_document_id_seq"'::regclass);


--
-- TOC entry 4830 (class 2604 OID 25878)
-- Name: Schedule schedule_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Schedule" ALTER COLUMN schedule_id SET DEFAULT nextval('public."Schedule_schedule_id_seq"'::regclass);


--
-- TOC entry 4831 (class 2604 OID 25879)
-- Name: StudentBalance balance_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StudentBalance" ALTER COLUMN balance_id SET DEFAULT nextval('public."StudentBalance_balance_id_seq"'::regclass);


--
-- TOC entry 4833 (class 2604 OID 25880)
-- Name: StudentParent student_parent_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StudentParent" ALTER COLUMN student_parent_id SET DEFAULT nextval('public."StudentParent_student_parent_id_seq"'::regclass);


--
-- TOC entry 4836 (class 2604 OID 25881)
-- Name: TeacherGroup teacher_group_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."TeacherGroup" ALTER COLUMN teacher_group_id SET DEFAULT nextval('public."TeacherGroup_teacher_group_id_seq"'::regclass);


--
-- TOC entry 4838 (class 2604 OID 25882)
-- Name: User user_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."User" ALTER COLUMN user_id SET DEFAULT nextval('public."User_user_id_seq"'::regclass);


--
-- TOC entry 4839 (class 2604 OID 25883)
-- Name: bonuslog bonuslog_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bonuslog ALTER COLUMN bonuslog_id SET DEFAULT nextval('public.bonuslog_bonuslog_id_seq'::regclass);


--
-- TOC entry 4842 (class 2604 OID 25884)
-- Name: user_group user_group_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_group ALTER COLUMN user_group_id SET DEFAULT nextval('public.user_group_user_group_id_seq'::regclass);


--
-- TOC entry 5066 (class 0 OID 25526)
-- Dependencies: 217
-- Data for Name: Attendance; Type: TABLE DATA; Schema: public; Owner: postgres
--



--
-- TOC entry 5068 (class 0 OID 25531)
-- Dependencies: 219
-- Data for Name: Booking; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (4, 11, 12, 'Отменено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (5, 11, 13, 'Отменено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (6, 11, 13, 'Отменено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (7, 11, 12, 'Отменено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (8, 11, 12, 'Отменено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (9, 11, 12, 'Отменено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (10, 12, 14, 'Активно');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (11, 13, 15, 'Активно');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (12, 12, 14, 'Отменено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (13, 13, 15, 'Отменено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (14, 13, 15, 'Подтверждено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (16, 9, 12, 'Отменено');
INSERT INTO public."Booking" (booking_id, user_id, lesson_id, status) VALUES (15, 9, 13, 'Отменено');


--
-- TOC entry 5070 (class 0 OID 25535)
-- Dependencies: 221
-- Data for Name: Course; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."Course" (course_id, title, description, status, duration, price, lessons_per_week) VALUES (2, 'GO - разработка', NULL, 'активен', NULL, 0, 1);
INSERT INTO public."Course" (course_id, title, description, status, duration, price, lessons_per_week) VALUES (3, 'Python интенсив', NULL, 'активен', NULL, 0, 1);
INSERT INTO public."Course" (course_id, title, description, status, duration, price, lessons_per_week) VALUES (1, 'iOS Development', 'Da', 'активен', '5 недель', 6000, 8);


--
-- TOC entry 5072 (class 0 OID 25546)
-- Dependencies: 223
-- Data for Name: Group; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."Group" (group_id, title, max_students, status, course_id) VALUES (1, 'iOS Development', 6, 'активна', 1);
INSERT INTO public."Group" (group_id, title, max_students, status, course_id) VALUES (2, 'GO', 40, 'активна', 2);
INSERT INTO public."Group" (group_id, title, max_students, status, course_id) VALUES (3, 'Python', 40, 'активна', 3);
INSERT INTO public."Group" (group_id, title, max_students, status, course_id) VALUES (4, 'akmsd', 222, 'активна', 3);


--
-- TOC entry 5074 (class 0 OID 25551)
-- Dependencies: 225
-- Data for Name: Lesson; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."Lesson" (lesson_id, status, teacher_id, schedule_id, "time", date) VALUES (14, 'Запланировано', 10, 3, '8:15', '2025-10-08');
INSERT INTO public."Lesson" (lesson_id, status, teacher_id, schedule_id, "time", date) VALUES (15, 'Запланировано', 10, 4, '8:15', '2025-10-09');
INSERT INTO public."Lesson" (lesson_id, status, teacher_id, schedule_id, "time", date) VALUES (16, 'Запланировано', 11, 5, '10:00', '2025-10-07');
INSERT INTO public."Lesson" (lesson_id, status, teacher_id, schedule_id, "time", date) VALUES (17, 'Запланировано', 11, 6, '10:00', '2025-10-08');
INSERT INTO public."Lesson" (lesson_id, status, teacher_id, schedule_id, "time", date) VALUES (18, 'Запланировано', 11, 7, '10:00', '2025-10-09');
INSERT INTO public."Lesson" (lesson_id, status, teacher_id, schedule_id, "time", date) VALUES (19, 'Запланировано', 11, 8, '10:00', '2025-10-06');
INSERT INTO public."Lesson" (lesson_id, status, teacher_id, schedule_id, "time", date) VALUES (12, 'Запланировано', 10, 1, '8:15', '2025-10-12');
INSERT INTO public."Lesson" (lesson_id, status, teacher_id, schedule_id, "time", date) VALUES (13, 'Запланировано', 10, 2, '8:15', '2025-10-15');


--
-- TOC entry 5076 (class 0 OID 25558)
-- Dependencies: 227
-- Data for Name: ManagerCredential; Type: TABLE DATA; Schema: public; Owner: postgres
--



--
-- TOC entry 5078 (class 0 OID 25566)
-- Dependencies: 229
-- Data for Name: ProofDocument; Type: TABLE DATA; Schema: public; Owner: postgres
--



--
-- TOC entry 5081 (class 0 OID 25572)
-- Dependencies: 232
-- Data for Name: Role; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."Role" (role_id, name) VALUES (6, 'Student');
INSERT INTO public."Role" (role_id, name) VALUES (1, 'Менеджер');
INSERT INTO public."Role" (role_id, name) VALUES (2, 'Родитель');
INSERT INTO public."Role" (role_id, name) VALUES (3, 'Ученик');
INSERT INTO public."Role" (role_id, name) VALUES (4, 'Учитель');


--
-- TOC entry 5082 (class 0 OID 25576)
-- Dependencies: 233
-- Data for Name: Schedule; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."Schedule" (schedule_id, day_of_week, lesson_type, teacher_id, group_id, start_time) VALUES (1, 1, 'Основное', 12, 1, '8:15');
INSERT INTO public."Schedule" (schedule_id, day_of_week, lesson_type, teacher_id, group_id, start_time) VALUES (2, 2, 'Основное', 12, 1, '8:15');
INSERT INTO public."Schedule" (schedule_id, day_of_week, lesson_type, teacher_id, group_id, start_time) VALUES (3, 3, 'Основное', 12, 2, '8:15');
INSERT INTO public."Schedule" (schedule_id, day_of_week, lesson_type, teacher_id, group_id, start_time) VALUES (4, 4, 'Основное', 12, 3, '8:15');
INSERT INTO public."Schedule" (schedule_id, day_of_week, lesson_type, teacher_id, group_id, start_time) VALUES (5, 2, 'Основное', 12, 4, '10:00');
INSERT INTO public."Schedule" (schedule_id, day_of_week, lesson_type, teacher_id, group_id, start_time) VALUES (6, 3, 'Основное', 12, 4, '10:00');
INSERT INTO public."Schedule" (schedule_id, day_of_week, lesson_type, teacher_id, group_id, start_time) VALUES (7, 4, 'Основное', 12, 4, '10:00');
INSERT INTO public."Schedule" (schedule_id, day_of_week, lesson_type, teacher_id, group_id, start_time) VALUES (8, 1, 'Основное', 12, 4, '10:00');


--
-- TOC entry 5084 (class 0 OID 25581)
-- Dependencies: 235
-- Data for Name: StudentBalance; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."StudentBalance" (balance_id, user_id, course_id, paid_until, lessons_count) VALUES (1, 4, 1, '2025-10-23', 1);
INSERT INTO public."StudentBalance" (balance_id, user_id, course_id, paid_until, lessons_count) VALUES (3, 6, 1, '2099-10-04', 1);
INSERT INTO public."StudentBalance" (balance_id, user_id, course_id, paid_until, lessons_count) VALUES (2, 5, 1, '2086-10-30', 1);
INSERT INTO public."StudentBalance" (balance_id, user_id, course_id, paid_until, lessons_count) VALUES (4, 7, 1, '2098-10-04', 1);
INSERT INTO public."StudentBalance" (balance_id, user_id, course_id, paid_until, lessons_count) VALUES (5, 8, 1, '2094-10-04', 1);
INSERT INTO public."StudentBalance" (balance_id, user_id, course_id, paid_until, lessons_count) VALUES (9, 11, 1, '2025-10-23', 9);
INSERT INTO public."StudentBalance" (balance_id, user_id, course_id, paid_until, lessons_count) VALUES (7, 12, 2, '2025-10-23', 5);
INSERT INTO public."StudentBalance" (balance_id, user_id, course_id, paid_until, lessons_count) VALUES (8, 13, 3, '2025-10-23', 7);
INSERT INTO public."StudentBalance" (balance_id, user_id, course_id, paid_until, lessons_count) VALUES (6, 9, 1, '2100-10-04', 2);


--
-- TOC entry 5086 (class 0 OID 25586)
-- Dependencies: 237
-- Data for Name: StudentParent; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."StudentParent" (student_parent_id, student_id, parent_id, relationship_type, is_active) VALUES (31, 12, 11, 'родитель', '1');
INSERT INTO public."StudentParent" (student_parent_id, student_id, parent_id, relationship_type, is_active) VALUES (32, 13, 11, 'родитель', '1');


--
-- TOC entry 5089 (class 0 OID 25594)
-- Dependencies: 240
-- Data for Name: Task; Type: TABLE DATA; Schema: public; Owner: postgres
--



--
-- TOC entry 5090 (class 0 OID 25598)
-- Dependencies: 241
-- Data for Name: TeacherGroup; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."TeacherGroup" (teacher_group_id, teacher_id, group_id, is_active) VALUES (1, 10, 1, 'активен');
INSERT INTO public."TeacherGroup" (teacher_group_id, teacher_id, group_id, is_active) VALUES (2, 11, 1, 'активен');


--
-- TOC entry 5092 (class 0 OID 25603)
-- Dependencies: 243
-- Data for Name: User; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (4, 'Маргарита', 'Дмитриевна', 'Маслова', 'margarita.maslova@gmail.com', '88002743818', 528471936, 'maslova', 3);
INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (5, 'Ангелина ', 'Тимуровна', 'Яковлева ', 'anglina.yakovleva@gmail.com', '88001906240', 193846275, 'ang', 3);
INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (6, 'Зоя', 'Фёдоровна', 'Леонтьева', 'zoya.leonteva@gmail.com', '88002892674', 746205813, 'ZOYA', 3);
INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (7, 'Анастасия', 'Даниловна', 'Смирнова', 'anastasiya.smirnova@gmail.com', '88003278984', 381529647, 'ananas', 3);
INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (8, 'Алиса', 'Николаевна', 'Волкова', 'alisa.volkova@gmail.com', '88006954134', 902753184, 'alice', 3);
INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (9, 'Дмитрий', 'Русланович', 'Михеев', 'dmitriy.mikheev@gmail.com', '88003495893', 12312332, 'фвфв', 3);
INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (11, 'Сергей', 'Мельников', 'Викторович', 'aleksandra.bogdanova@gmail.com', '88005553535', 13413, 'veryrasputin', 2);
INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (10, 'Дарья', 'Андреевна', 'Большакова', 'darya.bolshakova@gmail.com', '88008245090', 123, 'vtra9', 4);
INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (12, 'Виктор', 'Мельников', 'Сергеевич', 'stri2132ngв@gmail.com', '82312312123', 134134, 'qwe', 3);
INSERT INTO public."User" (user_id, first_name, second_name, last_name, email, phone_number, telegram_user_id, telegram_username, role_id) VALUES (13, 'Светлана', 'Мельникова', 'Сергеевна', 'roditel@gmai.com', '82222222222', 123123123, 'roditel', 3);


--
-- TOC entry 5094 (class 0 OID 25609)
-- Dependencies: 245
-- Data for Name: bonuslog; Type: TABLE DATA; Schema: public; Owner: postgres
--



--
-- TOC entry 5096 (class 0 OID 25615)
-- Dependencies: 247
-- Data for Name: user_group; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.user_group (user_group_id, user_id, group_id) VALUES (2, 8, 1);
INSERT INTO public.user_group (user_group_id, user_id, group_id) VALUES (3, 9, 1);
INSERT INTO public.user_group (user_group_id, user_id, group_id) VALUES (4, 7, 1);
INSERT INTO public.user_group (user_group_id, user_id, group_id) VALUES (5, 6, 1);
INSERT INTO public.user_group (user_group_id, user_id, group_id) VALUES (6, 5, 1);
INSERT INTO public.user_group (user_group_id, user_id, group_id) VALUES (1, 11, 1);
INSERT INTO public.user_group (user_group_id, user_id, group_id) VALUES (10, 12, 2);
INSERT INTO public.user_group (user_group_id, user_id, group_id) VALUES (11, 13, 3);


--
-- TOC entry 5118 (class 0 OID 0)
-- Dependencies: 218
-- Name: Attendance_attendance_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Attendance_attendance_id_seq"', 1, false);


--
-- TOC entry 5119 (class 0 OID 0)
-- Dependencies: 220
-- Name: Booking_booking_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Booking_booking_id_seq"', 16, true);


--
-- TOC entry 5120 (class 0 OID 0)
-- Dependencies: 222
-- Name: Course_course_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Course_course_id_seq"', 4, true);


--
-- TOC entry 5121 (class 0 OID 0)
-- Dependencies: 224
-- Name: Group_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Group_group_id_seq"', 3, true);


--
-- TOC entry 5122 (class 0 OID 0)
-- Dependencies: 226
-- Name: Lesson_lesson_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Lesson_lesson_id_seq"', 29, true);


--
-- TOC entry 5123 (class 0 OID 0)
-- Dependencies: 228
-- Name: ManagerCredential_credential_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."ManagerCredential_credential_id_seq"', 1, false);


--
-- TOC entry 5124 (class 0 OID 0)
-- Dependencies: 230
-- Name: ProofDocument_document_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."ProofDocument_document_id_seq"', 1, false);


--
-- TOC entry 5125 (class 0 OID 0)
-- Dependencies: 231
-- Name: Role_role_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Role_role_id_seq"', 6, true);


--
-- TOC entry 5126 (class 0 OID 0)
-- Dependencies: 234
-- Name: Schedule_schedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Schedule_schedule_id_seq"', 20, true);


--
-- TOC entry 5127 (class 0 OID 0)
-- Dependencies: 236
-- Name: StudentBalance_balance_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."StudentBalance_balance_id_seq"', 8, true);


--
-- TOC entry 5128 (class 0 OID 0)
-- Dependencies: 238
-- Name: StudentParent_student_parent_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."StudentParent_student_parent_id_seq"', 32, true);


--
-- TOC entry 5129 (class 0 OID 0)
-- Dependencies: 239
-- Name: Task_task_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Task_task_id_seq"', 3, true);


--
-- TOC entry 5130 (class 0 OID 0)
-- Dependencies: 242
-- Name: TeacherGroup_teacher_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."TeacherGroup_teacher_group_id_seq"', 5, true);


--
-- TOC entry 5131 (class 0 OID 0)
-- Dependencies: 244
-- Name: User_user_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."User_user_id_seq"', 15, true);


--
-- TOC entry 5132 (class 0 OID 0)
-- Dependencies: 246
-- Name: bonuslog_bonuslog_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bonuslog_bonuslog_id_seq', 1, false);


--
-- TOC entry 5133 (class 0 OID 0)
-- Dependencies: 248
-- Name: user_group_user_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.user_group_user_group_id_seq', 11, true);


--
-- TOC entry 4852 (class 2606 OID 25634)
-- Name: Attendance Attendance_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Attendance"
    ADD CONSTRAINT "Attendance_pkey" PRIMARY KEY (attendance_id);


--
-- TOC entry 4854 (class 2606 OID 25636)
-- Name: Attendance Attendance_student_id_lesson_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Attendance"
    ADD CONSTRAINT "Attendance_student_id_lesson_id_key" UNIQUE (student_id, lesson_id);


--
-- TOC entry 4856 (class 2606 OID 25638)
-- Name: Booking Booking_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Booking"
    ADD CONSTRAINT "Booking_pkey" PRIMARY KEY (booking_id);


--
-- TOC entry 4858 (class 2606 OID 25640)
-- Name: Course Course_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Course"
    ADD CONSTRAINT "Course_pkey" PRIMARY KEY (course_id);


--
-- TOC entry 4860 (class 2606 OID 25642)
-- Name: Group Group_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Group"
    ADD CONSTRAINT "Group_pkey" PRIMARY KEY (group_id);


--
-- TOC entry 4862 (class 2606 OID 25644)
-- Name: Lesson Lesson_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Lesson"
    ADD CONSTRAINT "Lesson_pkey" PRIMARY KEY (lesson_id);


--
-- TOC entry 4864 (class 2606 OID 25646)
-- Name: ManagerCredential ManagerCredential_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."ManagerCredential"
    ADD CONSTRAINT "ManagerCredential_pkey" PRIMARY KEY (credential_id);


--
-- TOC entry 4866 (class 2606 OID 25648)
-- Name: ManagerCredential ManagerCredential_user_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."ManagerCredential"
    ADD CONSTRAINT "ManagerCredential_user_id_key" UNIQUE (user_id);


--
-- TOC entry 4868 (class 2606 OID 25650)
-- Name: ProofDocument ProofDocument_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."ProofDocument"
    ADD CONSTRAINT "ProofDocument_pkey" PRIMARY KEY (document_id);


--
-- TOC entry 4870 (class 2606 OID 25652)
-- Name: Role Role_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Role"
    ADD CONSTRAINT "Role_pkey" PRIMARY KEY (role_id);


--
-- TOC entry 4872 (class 2606 OID 25654)
-- Name: Schedule Schedule_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Schedule"
    ADD CONSTRAINT "Schedule_pkey" PRIMARY KEY (schedule_id);


--
-- TOC entry 4874 (class 2606 OID 25656)
-- Name: StudentBalance StudentBalance_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StudentBalance"
    ADD CONSTRAINT "StudentBalance_pkey" PRIMARY KEY (balance_id);


--
-- TOC entry 4876 (class 2606 OID 25658)
-- Name: StudentParent StudentParent_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StudentParent"
    ADD CONSTRAINT "StudentParent_pkey" PRIMARY KEY (student_parent_id);


--
-- TOC entry 4878 (class 2606 OID 25660)
-- Name: StudentParent StudentParent_student_id_parent_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StudentParent"
    ADD CONSTRAINT "StudentParent_student_id_parent_id_key" UNIQUE (student_id, parent_id);


--
-- TOC entry 4880 (class 2606 OID 25662)
-- Name: Task Task_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Task"
    ADD CONSTRAINT "Task_pkey" PRIMARY KEY (task_id);


--
-- TOC entry 4882 (class 2606 OID 25664)
-- Name: TeacherGroup TeacherGroup_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."TeacherGroup"
    ADD CONSTRAINT "TeacherGroup_pkey" PRIMARY KEY (teacher_group_id);


--
-- TOC entry 4884 (class 2606 OID 25666)
-- Name: TeacherGroup TeacherGroup_teacher_id_group_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."TeacherGroup"
    ADD CONSTRAINT "TeacherGroup_teacher_id_group_id_key" UNIQUE (teacher_id, group_id);


--
-- TOC entry 4886 (class 2606 OID 25668)
-- Name: User User_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."User"
    ADD CONSTRAINT "User_email_key" UNIQUE (email);


--
-- TOC entry 4888 (class 2606 OID 25670)
-- Name: User User_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."User"
    ADD CONSTRAINT "User_pkey" PRIMARY KEY (user_id);


--
-- TOC entry 4890 (class 2606 OID 25672)
-- Name: User User_telegram_user_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."User"
    ADD CONSTRAINT "User_telegram_user_id_key" UNIQUE (telegram_user_id);


--
-- TOC entry 4892 (class 2606 OID 25674)
-- Name: bonuslog bonuslog_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bonuslog
    ADD CONSTRAINT bonuslog_pkey PRIMARY KEY (bonuslog_id);


--
-- TOC entry 4894 (class 2606 OID 25676)
-- Name: user_group user_group_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_group
    ADD CONSTRAINT user_group_pkey PRIMARY KEY (user_group_id);


--
-- TOC entry 4896 (class 2606 OID 25678)
-- Name: user_group user_group_user_id_group_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_group
    ADD CONSTRAINT user_group_user_id_group_id_key UNIQUE (user_id, group_id);


--
-- TOC entry 4920 (class 2620 OID 25679)
-- Name: user_group trg_check_group_capacity; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE CONSTRAINT TRIGGER trg_check_group_capacity AFTER INSERT OR DELETE ON public.user_group NOT DEFERRABLE INITIALLY IMMEDIATE FOR EACH ROW EXECUTE FUNCTION public.check_group_capacity();


--
-- TOC entry 4897 (class 2606 OID 25681)
-- Name: Attendance Attendance_lesson_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Attendance"
    ADD CONSTRAINT "Attendance_lesson_id_fkey" FOREIGN KEY (lesson_id) REFERENCES public."Lesson"(lesson_id);


--
-- TOC entry 4898 (class 2606 OID 25686)
-- Name: Attendance Attendance_student_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Attendance"
    ADD CONSTRAINT "Attendance_student_id_fkey" FOREIGN KEY (student_id) REFERENCES public."User"(user_id);


--
-- TOC entry 4899 (class 2606 OID 25691)
-- Name: Booking Booking_fk_lesson_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Booking"
    ADD CONSTRAINT "Booking_fk_lesson_id" FOREIGN KEY (lesson_id) REFERENCES public."Lesson"(lesson_id);


--
-- TOC entry 4900 (class 2606 OID 25696)
-- Name: Booking Booking_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Booking"
    ADD CONSTRAINT "Booking_fk_user_id" FOREIGN KEY (user_id) REFERENCES public."User"(user_id);


--
-- TOC entry 4901 (class 2606 OID 25701)
-- Name: Group Group_fk_course_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Group"
    ADD CONSTRAINT "Group_fk_course_id" FOREIGN KEY (course_id) REFERENCES public."Course"(course_id);


--
-- TOC entry 4902 (class 2606 OID 25706)
-- Name: Lesson Lesson_fk_schedule_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Lesson"
    ADD CONSTRAINT "Lesson_fk_schedule_id" FOREIGN KEY (schedule_id) REFERENCES public."Schedule"(schedule_id);


--
-- TOC entry 4903 (class 2606 OID 25711)
-- Name: Lesson Lesson_fk_teacher_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Lesson"
    ADD CONSTRAINT "Lesson_fk_teacher_id" FOREIGN KEY (teacher_id) REFERENCES public."User"(user_id);


--
-- TOC entry 4904 (class 2606 OID 25716)
-- Name: ManagerCredential ManagerCredential_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."ManagerCredential"
    ADD CONSTRAINT "ManagerCredential_user_id_fkey" FOREIGN KEY (user_id) REFERENCES public."User"(user_id) ON DELETE CASCADE;


--
-- TOC entry 4905 (class 2606 OID 25721)
-- Name: ProofDocument ProofDocument_fk_booking_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."ProofDocument"
    ADD CONSTRAINT "ProofDocument_fk_booking_id" FOREIGN KEY (booking_id) REFERENCES public."Booking"(booking_id);


--
-- TOC entry 4906 (class 2606 OID 25726)
-- Name: Schedule Schedule_fk_group_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Schedule"
    ADD CONSTRAINT "Schedule_fk_group_id" FOREIGN KEY (group_id) REFERENCES public."Group"(group_id);


--
-- TOC entry 4907 (class 2606 OID 25731)
-- Name: Schedule Schedule_fk_teacher_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Schedule"
    ADD CONSTRAINT "Schedule_fk_teacher_id" FOREIGN KEY (teacher_id) REFERENCES public."User"(user_id);


--
-- TOC entry 4908 (class 2606 OID 25736)
-- Name: StudentBalance StudentBalance_fk_course_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StudentBalance"
    ADD CONSTRAINT "StudentBalance_fk_course_id" FOREIGN KEY (course_id) REFERENCES public."Course"(course_id);


--
-- TOC entry 4909 (class 2606 OID 25741)
-- Name: StudentBalance StudentBalance_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StudentBalance"
    ADD CONSTRAINT "StudentBalance_fk_user_id" FOREIGN KEY (user_id) REFERENCES public."User"(user_id);


--
-- TOC entry 4910 (class 2606 OID 25746)
-- Name: StudentParent StudentParent_parent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StudentParent"
    ADD CONSTRAINT "StudentParent_parent_id_fkey" FOREIGN KEY (parent_id) REFERENCES public."User"(user_id) ON DELETE CASCADE;


--
-- TOC entry 4911 (class 2606 OID 25751)
-- Name: StudentParent StudentParent_student_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StudentParent"
    ADD CONSTRAINT "StudentParent_student_id_fkey" FOREIGN KEY (student_id) REFERENCES public."User"(user_id) ON DELETE CASCADE;


--
-- TOC entry 4912 (class 2606 OID 25756)
-- Name: Task Task_manager_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Task"
    ADD CONSTRAINT "Task_manager_id_fkey" FOREIGN KEY (manager_id) REFERENCES public."User"(user_id);


--
-- TOC entry 4913 (class 2606 OID 25761)
-- Name: TeacherGroup TeacherGroup_group_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."TeacherGroup"
    ADD CONSTRAINT "TeacherGroup_group_id_fkey" FOREIGN KEY (group_id) REFERENCES public."Group"(group_id) ON DELETE CASCADE;


--
-- TOC entry 4914 (class 2606 OID 25766)
-- Name: TeacherGroup TeacherGroup_teacher_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."TeacherGroup"
    ADD CONSTRAINT "TeacherGroup_teacher_id_fkey" FOREIGN KEY (teacher_id) REFERENCES public."User"(user_id) ON DELETE CASCADE;


--
-- TOC entry 4915 (class 2606 OID 25771)
-- Name: User User_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."User"
    ADD CONSTRAINT "User_role_id_fkey" FOREIGN KEY (role_id) REFERENCES public."Role"(role_id);


--
-- TOC entry 4916 (class 2606 OID 25776)
-- Name: bonuslog bonuslog_course_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bonuslog
    ADD CONSTRAINT bonuslog_course_id_fkey FOREIGN KEY (course_id) REFERENCES public."Course"(course_id) ON DELETE CASCADE;


--
-- TOC entry 4917 (class 2606 OID 25781)
-- Name: bonuslog bonuslog_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bonuslog
    ADD CONSTRAINT bonuslog_user_id_fkey FOREIGN KEY (user_id) REFERENCES public."User"(user_id) ON DELETE CASCADE;


--
-- TOC entry 4918 (class 2606 OID 25786)
-- Name: user_group user_group_group_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_group
    ADD CONSTRAINT user_group_group_id_fkey FOREIGN KEY (group_id) REFERENCES public."Group"(group_id);


--
-- TOC entry 4919 (class 2606 OID 25791)
-- Name: user_group user_group_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_group
    ADD CONSTRAINT user_group_user_id_fkey FOREIGN KEY (user_id) REFERENCES public."User"(user_id);


-- Completed on 2025-10-13 00:04:04

--
-- PostgreSQL database dump complete
--

