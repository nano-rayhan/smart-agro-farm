--
-- PostgreSQL database dump
--

\restrict IQCDdyHWXXkPumDG9kMQYYAcncZaTn8idIWIqXZsOdGKo246G180Atak6eY6n50

-- Dumped from database version 19.0
-- Dumped by pg_dump version 19.0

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
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


--
-- Name: cattle; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.cattle (
    farm_id uuid NOT NULL,
    serial_number character varying(50) NOT NULL,
    name character varying(100),
    photo character varying(255),
    gender character varying(10) NOT NULL,
    breed character varying(100),
    date_of_birth date,
    source character varying(20) NOT NULL,
    purchase_price numeric(12,2),
    purchase_date date,
    current_weight numeric(10,2),
    health_status character varying(30) NOT NULL,
    status character varying(20) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_cattle_gender CHECK (((gender)::text = ANY ((ARRAY['male'::character varying, 'female'::character varying])::text[]))),
    CONSTRAINT ck_cattle_source CHECK (((source)::text = ANY ((ARRAY['born'::character varying, 'purchased'::character varying])::text[]))),
    CONSTRAINT ck_cattle_status CHECK (((status)::text = ANY ((ARRAY['active'::character varying, 'sold'::character varying, 'deceased'::character varying])::text[]))),
    CONSTRAINT ck_cattle_weight CHECK (((current_weight IS NULL) OR (current_weight >= (0)::numeric)))
);


--
-- Name: cattle_sales; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.cattle_sales (
    farm_id uuid NOT NULL,
    cattle_id uuid NOT NULL,
    sale_date date NOT NULL,
    buyer_name character varying(120) NOT NULL,
    buyer_mobile character varying(20),
    sale_price numeric(12,2) NOT NULL,
    payment_status character varying(20) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_cattle_sale_payment CHECK (((payment_status)::text = ANY ((ARRAY['paid'::character varying, 'due'::character varying, 'partial'::character varying])::text[]))),
    CONSTRAINT ck_cattle_sale_positive CHECK ((sale_price > (0)::numeric))
);


--
-- Name: expenses; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.expenses (
    farm_id uuid NOT NULL,
    expense_date date NOT NULL,
    category character varying(50) NOT NULL,
    amount numeric(12,2) NOT NULL,
    description text,
    source_type character varying(30),
    source_id uuid,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_expense_positive CHECK ((amount > (0)::numeric))
);


--
-- Name: farms; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.farms (
    owner_id uuid NOT NULL,
    farm_name character varying(150) NOT NULL,
    address text NOT NULL,
    mobile character varying(20) NOT NULL,
    is_active boolean NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL
);


--
-- Name: feed_consumptions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.feed_consumptions (
    farm_id uuid NOT NULL,
    feed_type_id uuid NOT NULL,
    consumption_date date NOT NULL,
    quantity numeric(12,2) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_feed_consumption_positive CHECK ((quantity > (0)::numeric))
);


--
-- Name: feed_purchases; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.feed_purchases (
    farm_id uuid NOT NULL,
    feed_type_id uuid NOT NULL,
    purchase_date date NOT NULL,
    quantity numeric(12,2) NOT NULL,
    unit_price numeric(12,2) NOT NULL,
    total_cost numeric(12,2) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_feed_purchase_amounts CHECK (((quantity > (0)::numeric) AND (unit_price >= (0)::numeric) AND (total_cost >= (0)::numeric)))
);


--
-- Name: feed_types; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.feed_types (
    farm_id uuid NOT NULL,
    name character varying(120) NOT NULL,
    unit character varying(20) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL
);


--
-- Name: income; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.income (
    farm_id uuid NOT NULL,
    income_date date NOT NULL,
    category character varying(50) NOT NULL,
    amount numeric(12,2) NOT NULL,
    description text,
    source_type character varying(30),
    source_id uuid,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_income_positive CHECK ((amount > (0)::numeric))
);


--
-- Name: medical_records; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.medical_records (
    farm_id uuid NOT NULL,
    cattle_id uuid NOT NULL,
    treatment_date date NOT NULL,
    disease_name character varying(150) NOT NULL,
    description text,
    treatment_details text,
    medicine_name character varying(150),
    cost numeric(12,2) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_medical_cost_nonnegative CHECK ((cost >= (0)::numeric))
);


--
-- Name: milk_records; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.milk_records (
    farm_id uuid NOT NULL,
    cattle_id uuid NOT NULL,
    record_date date NOT NULL,
    morning_milk numeric(10,2) NOT NULL,
    afternoon_milk numeric(10,2) NOT NULL,
    total_milk numeric(10,2) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_milk_nonnegative CHECK (((morning_milk >= (0)::numeric) AND (afternoon_milk >= (0)::numeric) AND (total_milk >= (0)::numeric)))
);


--
-- Name: milk_sales; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.milk_sales (
    farm_id uuid NOT NULL,
    sale_date date NOT NULL,
    quantity_liters numeric(10,2) NOT NULL,
    rate_per_liter numeric(10,2) NOT NULL,
    total_amount numeric(12,2) NOT NULL,
    buyer_name character varying(120),
    payment_status character varying(20) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_milk_sale_amounts CHECK (((quantity_liters > (0)::numeric) AND (rate_per_liter >= (0)::numeric) AND (total_amount >= (0)::numeric))),
    CONSTRAINT ck_milk_sale_payment CHECK (((payment_status)::text = ANY ((ARRAY['paid'::character varying, 'due'::character varying, 'partial'::character varying])::text[])))
);


--
-- Name: salary_payments; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.salary_payments (
    farm_id uuid NOT NULL,
    staff_id uuid NOT NULL,
    payment_date date NOT NULL,
    amount numeric(12,2) NOT NULL,
    payment_month character varying(7) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_salary_amount_positive CHECK ((amount > (0)::numeric))
);


--
-- Name: staff; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.staff (
    farm_id uuid NOT NULL,
    user_id uuid,
    name character varying(120) NOT NULL,
    mobile character varying(20) NOT NULL,
    address text,
    role character varying(50) NOT NULL,
    monthly_salary numeric(12,2) NOT NULL,
    is_active boolean NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_staff_salary_nonnegative CHECK ((monthly_salary >= (0)::numeric))
);


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    full_name character varying(120) NOT NULL,
    mobile character varying(20) NOT NULL,
    password_hash character varying(255) NOT NULL,
    role character varying(20) NOT NULL,
    farm_id uuid,
    is_active boolean NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL
);


--
-- Name: vaccinations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.vaccinations (
    farm_id uuid NOT NULL,
    cattle_id uuid NOT NULL,
    vaccine_name character varying(150) NOT NULL,
    vaccination_date date NOT NULL,
    next_due_date date,
    notes text,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL
);


--
-- Name: weight_records; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.weight_records (
    farm_id uuid NOT NULL,
    cattle_id uuid NOT NULL,
    recorded_date date NOT NULL,
    weight numeric(10,2) NOT NULL,
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    CONSTRAINT ck_weight_positive CHECK ((weight > (0)::numeric))
);


--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.alembic_version (version_num) FROM stdin;
161097f6b7aa
\.


--
-- Data for Name: cattle; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.cattle (farm_id, serial_number, name, photo, gender, breed, date_of_birth, source, purchase_price, purchase_date, current_weight, health_status, status, id, created_at, updated_at) FROM stdin;
86625104-9a5f-44b2-9744-f99785f61d5f	S-1	jessy	\N	female	Frijiyan	\N	purchased	50000.00	\N	\N	healthy	sold	c411bfa7-545d-4be0-9ef0-ef95be283b70	2026-12-12 20:07:21.269636+06	2026-12-13 20:36:28.83318+06
\.


--
-- Data for Name: cattle_sales; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.cattle_sales (farm_id, cattle_id, sale_date, buyer_name, buyer_mobile, sale_price, payment_status, id, created_at, updated_at) FROM stdin;
86625104-9a5f-44b2-9744-f99785f61d5f	c411bfa7-545d-4be0-9ef0-ef95be283b70	2026-12-13	Narul	\N	50000.00	paid	649d0774-30c6-4049-af06-143e184b1bff	2026-12-13 20:36:28.849275+06	2026-12-13 20:36:28.849275+06
\.


--
-- Data for Name: expenses; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.expenses (farm_id, expense_date, category, amount, description, source_type, source_id, id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: farms; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.farms (owner_id, farm_name, address, mobile, is_active, id, created_at, updated_at) FROM stdin;
0b1a1a90-5125-4f43-b684-23c6ae573f92	Rayhan agro	Narsingdi	01910501378	t	86625104-9a5f-44b2-9744-f99785f61d5f	2026-12-12 18:52:14.917401+06	2026-12-12 18:52:14.917401+06
\.


--
-- Data for Name: feed_consumptions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.feed_consumptions (farm_id, feed_type_id, consumption_date, quantity, id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: feed_purchases; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.feed_purchases (farm_id, feed_type_id, purchase_date, quantity, unit_price, total_cost, id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: feed_types; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.feed_types (farm_id, name, unit, id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: income; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.income (farm_id, income_date, category, amount, description, source_type, source_id, id, created_at, updated_at) FROM stdin;
86625104-9a5f-44b2-9744-f99785f61d5f	2026-12-12	দুধ বিক্রি	1200.00	\N	\N	\N	a0839776-f552-4312-b73b-ff79ef887813	2026-12-12 20:08:45.489039+06	2026-12-12 20:08:45.489039+06
86625104-9a5f-44b2-9744-f99785f61d5f	2026-12-13	গরু বিক্রি	50000.00	গরু S-1 বিক্রি — Narul	cattle_sale	\N	754a8aa9-52ad-4062-ab1e-83d9188a401e	2026-12-13 20:36:28.859941+06	2026-12-13 20:36:28.859941+06
\.


--
-- Data for Name: medical_records; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.medical_records (farm_id, cattle_id, treatment_date, disease_name, description, treatment_details, medicine_name, cost, id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: milk_records; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.milk_records (farm_id, cattle_id, record_date, morning_milk, afternoon_milk, total_milk, id, created_at, updated_at) FROM stdin;
86625104-9a5f-44b2-9744-f99785f61d5f	c411bfa7-545d-4be0-9ef0-ef95be283b70	2026-12-12	20.00	0.00	20.00	800180f8-b8b0-4bd1-9974-158053e0ac5e	2026-12-12 20:07:53.254219+06	2026-12-12 20:07:53.254219+06
\.


--
-- Data for Name: milk_sales; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.milk_sales (farm_id, sale_date, quantity_liters, rate_per_liter, total_amount, buyer_name, payment_status, id, created_at, updated_at) FROM stdin;
86625104-9a5f-44b2-9744-f99785f61d5f	2026-12-12	20.00	60.00	1200.00	\N	paid	5e971ba7-b716-447e-9a7d-6578008c940e	2026-12-12 20:08:16.26564+06	2026-12-12 20:08:16.26564+06
\.


--
-- Data for Name: salary_payments; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.salary_payments (farm_id, staff_id, payment_date, amount, payment_month, id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: staff; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.staff (farm_id, user_id, name, mobile, address, role, monthly_salary, is_active, id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.users (full_name, mobile, password_hash, role, farm_id, is_active, id, created_at, updated_at) FROM stdin;
Md Rayhan	01910501378	$2b$12$oJk.7zNNaTgWBH8IKS6lauWfYcYWybL02QVyv0FjfiGWNl.jC1msq	owner	86625104-9a5f-44b2-9744-f99785f61d5f	t	0b1a1a90-5125-4f43-b684-23c6ae573f92	2026-12-12 18:52:14.866736+06	2026-12-12 18:52:14.930393+06
\.


--
-- Data for Name: vaccinations; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.vaccinations (farm_id, cattle_id, vaccine_name, vaccination_date, next_due_date, notes, id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: weight_records; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.weight_records (farm_id, cattle_id, recorded_date, weight, id, created_at, updated_at) FROM stdin;
\.


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: cattle cattle_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cattle
    ADD CONSTRAINT cattle_pkey PRIMARY KEY (id);


--
-- Name: cattle_sales cattle_sales_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cattle_sales
    ADD CONSTRAINT cattle_sales_pkey PRIMARY KEY (id);


--
-- Name: expenses expenses_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expenses
    ADD CONSTRAINT expenses_pkey PRIMARY KEY (id);


--
-- Name: farms farms_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.farms
    ADD CONSTRAINT farms_pkey PRIMARY KEY (id);


--
-- Name: feed_consumptions feed_consumptions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_consumptions
    ADD CONSTRAINT feed_consumptions_pkey PRIMARY KEY (id);


--
-- Name: feed_purchases feed_purchases_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_purchases
    ADD CONSTRAINT feed_purchases_pkey PRIMARY KEY (id);


--
-- Name: feed_types feed_types_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_types
    ADD CONSTRAINT feed_types_pkey PRIMARY KEY (id);


--
-- Name: income income_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.income
    ADD CONSTRAINT income_pkey PRIMARY KEY (id);


--
-- Name: medical_records medical_records_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.medical_records
    ADD CONSTRAINT medical_records_pkey PRIMARY KEY (id);


--
-- Name: milk_records milk_records_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.milk_records
    ADD CONSTRAINT milk_records_pkey PRIMARY KEY (id);


--
-- Name: milk_sales milk_sales_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.milk_sales
    ADD CONSTRAINT milk_sales_pkey PRIMARY KEY (id);


--
-- Name: salary_payments salary_payments_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.salary_payments
    ADD CONSTRAINT salary_payments_pkey PRIMARY KEY (id);


--
-- Name: staff staff_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff
    ADD CONSTRAINT staff_pkey PRIMARY KEY (id);


--
-- Name: cattle uq_cattle_farm_serial; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cattle
    ADD CONSTRAINT uq_cattle_farm_serial UNIQUE (farm_id, serial_number);


--
-- Name: cattle uq_cattle_id_farm; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cattle
    ADD CONSTRAINT uq_cattle_id_farm UNIQUE (id, farm_id);


--
-- Name: cattle_sales uq_cattle_single_sale; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cattle_sales
    ADD CONSTRAINT uq_cattle_single_sale UNIQUE (farm_id, cattle_id);


--
-- Name: feed_types uq_feed_id_farm; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_types
    ADD CONSTRAINT uq_feed_id_farm UNIQUE (id, farm_id);


--
-- Name: feed_types uq_feed_type_farm_name; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_types
    ADD CONSTRAINT uq_feed_type_farm_name UNIQUE (farm_id, name);


--
-- Name: milk_records uq_milk_daily_cattle; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.milk_records
    ADD CONSTRAINT uq_milk_daily_cattle UNIQUE (farm_id, cattle_id, record_date);


--
-- Name: staff uq_staff_farm_mobile; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff
    ADD CONSTRAINT uq_staff_farm_mobile UNIQUE (farm_id, mobile);


--
-- Name: staff uq_staff_farm_user; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff
    ADD CONSTRAINT uq_staff_farm_user UNIQUE (farm_id, user_id);


--
-- Name: staff uq_staff_id_farm; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff
    ADD CONSTRAINT uq_staff_id_farm UNIQUE (id, farm_id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: vaccinations vaccinations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vaccinations
    ADD CONSTRAINT vaccinations_pkey PRIMARY KEY (id);


--
-- Name: weight_records weight_records_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.weight_records
    ADD CONSTRAINT weight_records_pkey PRIMARY KEY (id);


--
-- Name: ix_cattle_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_cattle_farm_id ON public.cattle USING btree (farm_id);


--
-- Name: ix_cattle_sales_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_cattle_sales_farm_id ON public.cattle_sales USING btree (farm_id);


--
-- Name: ix_expenses_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_expenses_farm_id ON public.expenses USING btree (farm_id);


--
-- Name: ix_farms_owner_active; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_farms_owner_active ON public.farms USING btree (owner_id, is_active);


--
-- Name: ix_farms_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_farms_owner_id ON public.farms USING btree (owner_id);


--
-- Name: ix_feed_consumptions_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_feed_consumptions_farm_id ON public.feed_consumptions USING btree (farm_id);


--
-- Name: ix_feed_purchases_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_feed_purchases_farm_id ON public.feed_purchases USING btree (farm_id);


--
-- Name: ix_feed_types_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_feed_types_farm_id ON public.feed_types USING btree (farm_id);


--
-- Name: ix_income_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_income_farm_id ON public.income USING btree (farm_id);


--
-- Name: ix_medical_records_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_medical_records_farm_id ON public.medical_records USING btree (farm_id);


--
-- Name: ix_milk_records_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_milk_records_farm_id ON public.milk_records USING btree (farm_id);


--
-- Name: ix_milk_sales_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_milk_sales_farm_id ON public.milk_sales USING btree (farm_id);


--
-- Name: ix_salary_payments_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_salary_payments_farm_id ON public.salary_payments USING btree (farm_id);


--
-- Name: ix_staff_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_staff_farm_id ON public.staff USING btree (farm_id);


--
-- Name: ix_users_mobile; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_users_mobile ON public.users USING btree (mobile);


--
-- Name: ix_vaccination_due; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_vaccination_due ON public.vaccinations USING btree (farm_id, next_due_date);


--
-- Name: ix_vaccinations_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_vaccinations_farm_id ON public.vaccinations USING btree (farm_id);


--
-- Name: ix_weight_records_farm_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_weight_records_farm_id ON public.weight_records USING btree (farm_id);


--
-- Name: cattle cattle_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cattle
    ADD CONSTRAINT cattle_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: cattle_sales cattle_sales_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cattle_sales
    ADD CONSTRAINT cattle_sales_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: expenses expenses_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expenses
    ADD CONSTRAINT expenses_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: farms farms_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.farms
    ADD CONSTRAINT farms_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: feed_consumptions feed_consumptions_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_consumptions
    ADD CONSTRAINT feed_consumptions_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: feed_purchases feed_purchases_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_purchases
    ADD CONSTRAINT feed_purchases_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: feed_types feed_types_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_types
    ADD CONSTRAINT feed_types_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: cattle_sales fk_cattle_sale_same_farm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cattle_sales
    ADD CONSTRAINT fk_cattle_sale_same_farm FOREIGN KEY (cattle_id, farm_id) REFERENCES public.cattle(id, farm_id) ON DELETE RESTRICT;


--
-- Name: feed_consumptions fk_feed_consumption_same_farm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_consumptions
    ADD CONSTRAINT fk_feed_consumption_same_farm FOREIGN KEY (feed_type_id, farm_id) REFERENCES public.feed_types(id, farm_id) ON DELETE RESTRICT;


--
-- Name: feed_purchases fk_feed_purchase_same_farm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feed_purchases
    ADD CONSTRAINT fk_feed_purchase_same_farm FOREIGN KEY (feed_type_id, farm_id) REFERENCES public.feed_types(id, farm_id) ON DELETE RESTRICT;


--
-- Name: medical_records fk_medical_cattle_same_farm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.medical_records
    ADD CONSTRAINT fk_medical_cattle_same_farm FOREIGN KEY (cattle_id, farm_id) REFERENCES public.cattle(id, farm_id) ON DELETE RESTRICT;


--
-- Name: milk_records fk_milk_cattle_same_farm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.milk_records
    ADD CONSTRAINT fk_milk_cattle_same_farm FOREIGN KEY (cattle_id, farm_id) REFERENCES public.cattle(id, farm_id) ON DELETE RESTRICT;


--
-- Name: salary_payments fk_salary_staff_same_farm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.salary_payments
    ADD CONSTRAINT fk_salary_staff_same_farm FOREIGN KEY (staff_id, farm_id) REFERENCES public.staff(id, farm_id) ON DELETE RESTRICT;


--
-- Name: vaccinations fk_vaccination_cattle_same_farm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vaccinations
    ADD CONSTRAINT fk_vaccination_cattle_same_farm FOREIGN KEY (cattle_id, farm_id) REFERENCES public.cattle(id, farm_id) ON DELETE RESTRICT;


--
-- Name: weight_records fk_weight_cattle_same_farm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.weight_records
    ADD CONSTRAINT fk_weight_cattle_same_farm FOREIGN KEY (cattle_id, farm_id) REFERENCES public.cattle(id, farm_id) ON DELETE RESTRICT;


--
-- Name: income income_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.income
    ADD CONSTRAINT income_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: medical_records medical_records_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.medical_records
    ADD CONSTRAINT medical_records_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: milk_records milk_records_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.milk_records
    ADD CONSTRAINT milk_records_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: milk_sales milk_sales_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.milk_sales
    ADD CONSTRAINT milk_sales_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: salary_payments salary_payments_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.salary_payments
    ADD CONSTRAINT salary_payments_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: staff staff_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff
    ADD CONSTRAINT staff_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: staff staff_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff
    ADD CONSTRAINT staff_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: vaccinations vaccinations_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vaccinations
    ADD CONSTRAINT vaccinations_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- Name: weight_records weight_records_farm_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.weight_records
    ADD CONSTRAINT weight_records_farm_id_fkey FOREIGN KEY (farm_id) REFERENCES public.farms(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict IQCDdyHWXXkPumDG9kMQYYAcncZaTn8idIWIqXZsOdGKo246G180Atak6eY6n50

