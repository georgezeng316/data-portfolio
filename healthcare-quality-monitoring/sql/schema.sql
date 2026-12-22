--
-- PostgreSQL database dump
--

\restrict egchUIbjkyQcvedxVqm4UH4yev6T3K8fHjXc3EhpbXZ6nA4rv4BlzKd1atPMr59

-- Dumped from database version 18.7
-- Dumped by pg_dump version 18.7

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: data_quality_metrics; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.data_quality_metrics (
    metric_id integer NOT NULL,
    run_id character varying(36) NOT NULL,
    check_timestamp timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    dataset_name character varying(100),
    pipeline_stage character varying(30),
    metric_name character varying(100),
    metric_value numeric
);


ALTER TABLE public.data_quality_metrics OWNER TO postgres;

--
-- Name: data_quality_metrics_metric_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.data_quality_metrics_metric_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.data_quality_metrics_metric_id_seq OWNER TO postgres;

--
-- Name: data_quality_metrics_metric_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.data_quality_metrics_metric_id_seq OWNED BY public.data_quality_metrics.metric_id;


--
-- Name: dim_hospitals; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.dim_hospitals (
    facility_id character varying(20) NOT NULL,
    hospital_name character varying(255),
    address character varying(255),
    city character varying(100),
    state character varying(10),
    zip_code character varying(20),
    county character varying(100),
    hospital_type character varying(100),
    hospital_ownership character varying(100),
    emergency_services character varying(10),
    birthing_friendly character varying(10),
    overall_rating integer,
    overall_rating_footnote character varying(10)
);


ALTER TABLE public.dim_hospitals OWNER TO postgres;

--
-- Name: etl_audit_log; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.etl_audit_log (
    audit_id integer NOT NULL,
    run_id character varying(36) NOT NULL,
    "timestamp" timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    etl_stage character varying(50),
    dataset_name character varying(100),
    rows_loaded integer,
    error_message text,
    status character varying(50)
);


ALTER TABLE public.etl_audit_log OWNER TO postgres;

--
-- Name: etl_audit_log_audit_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.etl_audit_log_audit_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.etl_audit_log_audit_id_seq OWNER TO postgres;

--
-- Name: etl_audit_log_audit_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.etl_audit_log_audit_id_seq OWNED BY public.etl_audit_log.audit_id;


--
-- Name: fact_hcahps; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.fact_hcahps (
    id integer NOT NULL,
    facility_id character varying(20),
    hcahps_measure_id character varying(100),
    hcahps_question text,
    hcahps_answer_description text,
    patient_survey_star_rating integer,
    patient_survey_star_rating_footnote character varying(10),
    hcahps_answer_percent integer,
    hcahps_answer_percent_footnote character varying(10),
    start_date date,
    end_date date
);


ALTER TABLE public.fact_hcahps OWNER TO postgres;

--
-- Name: fact_hcahps_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.fact_hcahps_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.fact_hcahps_id_seq OWNER TO postgres;

--
-- Name: fact_hcahps_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.fact_hcahps_id_seq OWNED BY public.fact_hcahps.id;


--
-- Name: fact_spending; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.fact_spending (
    id integer NOT NULL,
    facility_id character varying(20),
    measure_id character varying(100),
    measure_name text,
    score numeric(4,2),
    footnote character varying(10),
    start_date date,
    end_date date
);


ALTER TABLE public.fact_spending OWNER TO postgres;

--
-- Name: fact_spending_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.fact_spending_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.fact_spending_id_seq OWNER TO postgres;

--
-- Name: fact_spending_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.fact_spending_id_seq OWNED BY public.fact_spending.id;


--
-- Name: fact_timely_care; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.fact_timely_care (
    id integer NOT NULL,
    facility_id character varying(20),
    condition character varying(100),
    measure_id character varying(100),
    measure_name text,
    score character varying(50),
    score_numeric numeric(6,2),
    score_category character varying(10),
    score_category_rank integer,
    sample integer,
    footnote character varying(10),
    start_date date,
    end_date date
);


ALTER TABLE public.fact_timely_care OWNER TO postgres;

--
-- Name: fact_timely_care_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.fact_timely_care_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.fact_timely_care_id_seq OWNER TO postgres;

--
-- Name: fact_timely_care_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.fact_timely_care_id_seq OWNED BY public.fact_timely_care.id;


--
-- Name: fact_unplanned_visits; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.fact_unplanned_visits (
    id integer NOT NULL,
    facility_id character varying(20),
    measure_id character varying(100),
    measure_name text,
    compared_to_national character varying(100),
    score numeric(4,1),
    denominator integer,
    footnote character varying(10),
    start_date date,
    end_date date
);


ALTER TABLE public.fact_unplanned_visits OWNER TO postgres;

--
-- Name: fact_unplanned_visits_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.fact_unplanned_visits_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.fact_unplanned_visits_id_seq OWNER TO postgres;

--
-- Name: fact_unplanned_visits_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.fact_unplanned_visits_id_seq OWNED BY public.fact_unplanned_visits.id;


--
-- Name: footnote_crosswalk; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.footnote_crosswalk (
    footnote character varying(20),
    footnote_text character varying(300)
);


ALTER TABLE public.footnote_crosswalk OWNER TO postgres;

--
-- Name: data_quality_metrics metric_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.data_quality_metrics ALTER COLUMN metric_id SET DEFAULT nextval('public.data_quality_metrics_metric_id_seq'::regclass);


--
-- Name: etl_audit_log audit_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etl_audit_log ALTER COLUMN audit_id SET DEFAULT nextval('public.etl_audit_log_audit_id_seq'::regclass);


--
-- Name: fact_hcahps id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.fact_hcahps ALTER COLUMN id SET DEFAULT nextval('public.fact_hcahps_id_seq'::regclass);


--
-- Name: fact_spending id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.fact_spending ALTER COLUMN id SET DEFAULT nextval('public.fact_spending_id_seq'::regclass);


--
-- Name: fact_timely_care id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.fact_timely_care ALTER COLUMN id SET DEFAULT nextval('public.fact_timely_care_id_seq'::regclass);


--
-- Name: fact_unplanned_visits id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.fact_unplanned_visits ALTER COLUMN id SET DEFAULT nextval('public.fact_unplanned_visits_id_seq'::regclass);


--
-- Name: data_quality_metrics data_quality_metrics_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.data_quality_metrics
    ADD CONSTRAINT data_quality_metrics_pkey PRIMARY KEY (metric_id);


--
-- Name: dim_hospitals dim_hospitals_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.dim_hospitals
    ADD CONSTRAINT dim_hospitals_pkey PRIMARY KEY (facility_id);


--
-- Name: etl_audit_log etl_audit_log_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etl_audit_log
    ADD CONSTRAINT etl_audit_log_pkey PRIMARY KEY (audit_id);


--
-- Name: fact_hcahps fact_hcahps_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.fact_hcahps
    ADD CONSTRAINT fact_hcahps_pkey PRIMARY KEY (id);


--
-- Name: fact_spending fact_spending_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.fact_spending
    ADD CONSTRAINT fact_spending_pkey PRIMARY KEY (id);


--
-- Name: fact_timely_care fact_timely_care_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.fact_timely_care
    ADD CONSTRAINT fact_timely_care_pkey PRIMARY KEY (id);


--
-- Name: fact_unplanned_visits fact_unplanned_visits_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.fact_unplanned_visits
    ADD CONSTRAINT fact_unplanned_visits_pkey PRIMARY KEY (id);


--
-- PostgreSQL database dump complete
--

\unrestrict egchUIbjkyQcvedxVqm4UH4yev6T3K8fHjXc3EhpbXZ6nA4rv4BlzKd1atPMr59

