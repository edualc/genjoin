create index person_id_aka_name on aka_name(person_id);
create index kind_id_aka_title on aka_title(kind_id);
create index movie_id_aka_title on aka_title(movie_id);
create index movie_id_cast_info on cast_info(movie_id);
create index person_id_cast_info on cast_info(person_id);
create index person_role_id_cast_info on cast_info(person_role_id);
create index role_id_cast_info on cast_info(role_id);
create index movie_id_complete_cast on complete_cast(movie_id);
create index status_id_complete_cast on complete_cast(status_id);
create index subject_id_complete_cast on complete_cast(subject_id);
create index company_id_movie_companies on movie_companies(company_id);
create index company_type_id_movie_companies on movie_companies(company_type_id);
create index movie_id_movie_companies on movie_companies(movie_id);
create index info_type_id_movie_info on movie_info(info_type_id);
create index movie_id_movie_info on movie_info(movie_id);
create index info_type_id_movie_info_idx on movie_info_idx(info_type_id);
create index movie_id_movie_info_idx on movie_info_idx(movie_id);
create index keyword_id_movie_keyword on movie_keyword(keyword_id);
create index movie_id_movie_keyword on movie_keyword(movie_id);
create index link_type_id_movie_link on movie_link(link_type_id);
create index linked_movie_id_movie_link on movie_link(linked_movie_id);
create index movie_id_movie_link on movie_link(movie_id);
create index info_type_id_person_info on person_info(info_type_id);
create index person_id_person_info on person_info(person_id);
create index kind_id_title on title(kind_id);



ALTER TABLE title ADD FOREIGN KEY (kind_id) REFERENCES kind_type;

-- REPLACE: ALTER TABLE aka_name ADD FOREIGN KEY (id) REFERENCES name;
-- NEW: ALTER TABLE aka_name ADD FOREIGN KEY (person_id) REFERENCES name;
ALTER TABLE aka_name ADD FOREIGN KEY (person_id) REFERENCES name;

-- NOW SHOULD WORK: ALTER TABLE cast_info ADD FOREIGN KEY (person_id) REFERENCES aka_name;
--
-- imdbload=# ALTER TABLE cast_info ADD FOREIGN KEY (person_id) REFERENCES aka_name;
-- ERROR:  insert or update on table "cast_info" violates foreign key constraint "cast_info_person_id_fkey"
-- DETAIL:  Key (person_id)=(901344) is not present in table "aka_name".
ALTER TABLE cast_info ADD FOREIGN KEY (person_id) REFERENCES aka_name;
ALTER TABLE cast_info ADD FOREIGN KEY (movie_id) REFERENCES title;
ALTER TABLE cast_info ADD FOREIGN KEY (person_role_id) REFERENCES char_name;
ALTER TABLE cast_info ADD FOREIGN KEY (role_id) REFERENCES role_type;

ALTER TABLE complete_cast ADD FOREIGN KEY (movie_id) REFERENCES title;
ALTER TABLE complete_cast ADD FOREIGN KEY (subject_id) REFERENCES comp_cast_type;
ALTER TABLE complete_cast ADD FOREIGN KEY (status_id) REFERENCES comp_cast_type;

ALTER TABLE movie_companies ADD FOREIGN KEY (movie_id) REFERENCES title;
-- NEW: ALTER TABLE movie_companies ADD FOREIGN KEY (company_id) REFERENCES company_name;
ALTER TABLE movie_companies ADD FOREIGN KEY (company_id) REFERENCES company_name;
-- NEW: ALTER TABLE movie_companies ADD FOREIGN KEY (company_type_id) REFERENCES company_type;
ALTER TABLE movie_companies ADD FOREIGN KEY (company_type_id) REFERENCES company_type;

ALTER TABLE movie_info ADD FOREIGN KEY (movie_id) REFERENCES title;
ALTER TABLE movie_info ADD FOREIGN KEY (info_type_id) REFERENCES info_type;

ALTER TABLE movie_info_idx ADD FOREIGN KEY (movie_id) REFERENCES title;
ALTER TABLE movie_info_idx ADD FOREIGN KEY (info_type_id) REFERENCES info_type;

ALTER TABLE movie_keyword ADD FOREIGN KEY (movie_id) REFERENCES title;
ALTER TABLE movie_keyword ADD FOREIGN KEY (keyword_id) REFERENCES keyword;

ALTER TABLE movie_link ADD FOREIGN KEY (movie_id) REFERENCES title;
ALTER TABLE movie_link ADD FOREIGN KEY (link_type_id) REFERENCES link_type;
-- NEW: ALTER TABLE movie_link ADD FOREIGN KEY (linked_movie_id) REFERENCES title;
ALTER TABLE movie_link ADD FOREIGN KEY (linked_movie_id) REFERENCES title;

ALTER TABLE person_info ADD FOREIGN KEY (person_id) REFERENCES name;
ALTER TABLE person_info ADD FOREIGN KEY (info_type_id) REFERENCES info_type;

-- NEW: ALTER TABLE aka_title ADD FOREIGN KEY (kind_id) REFERENCES info_type;
ALTER TABLE aka_title ADD FOREIGN KEY (kind_id) REFERENCES info_type;
-- NEW: ALTER TABLE aka_title ADD FOREIGN KEY (movie_id) REFERENCES kind_type;
--
-- imdbload=# ALTER TABLE aka_title ADD FOREIGN KEY (movie_id) REFERENCES kind_type;
-- ERROR:  insert or update on table "aka_title" violates foreign key constraint "aka_title_movie_id_fkey"
-- DETAIL:  Key (movie_id)=(833595) is not present in table "kind_type".
ALTER TABLE aka_title ADD FOREIGN KEY (movie_id) REFERENCES kind_type;
