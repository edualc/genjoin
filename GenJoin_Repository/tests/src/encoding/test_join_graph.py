import os
import sys
sys.path.append(os.getcwd())

import unittest
import networkx as nx
from src.encoding.join_graph import JoinGraph
from src.encoding.encoder import PSTEncoder


class TestJoinGraph(unittest.TestCase):
    
    def test_creation(self):
        query = """
        SELECT MIN(mc.note) AS production_note,
            MIN(t.title) AS movie_title,
            MIN(t.production_year) AS movie_year
        FROM company_type AS ct,
            info_type AS it,
            movie_companies AS mc,
            movie_info_idx AS mi_idx,
            title AS t
        WHERE ct.kind = 'production companies'
        AND it.info = 'top 250 rank'
        AND mc.note NOT LIKE '%(as Metro-Goldwyn-Mayer Pictures)%'
        AND (mc.note LIKE '%(co-production)%' OR mc.note LIKE '%(presents)%')
        AND ct.id = mc.company_type_id
        AND t.id = mc.movie_id
        AND t.id = mi_idx.movie_id
        AND mc.movie_id = mi_idx.movie_id
        AND it.id = mi_idx.info_type_id;
        """

        query = """
        SELECT MIN(cn1.name) AS first_company,
            MIN(cn2.name) AS second_company,
            MIN(mi_idx1.info) AS first_rating,
            MIN(mi_idx2.info) AS second_rating,
            MIN(t1.title) AS first_movie,
            MIN(t2.title) AS second_movie
        FROM company_name AS cn1,
            company_name AS cn2,
            info_type AS it1,
            info_type AS it2,
            kind_type AS kt1,
            kind_type AS kt2,
            link_type AS lt,
            movie_companies AS mc1,
            movie_companies AS mc2,
            movie_info_idx AS mi_idx1,
            movie_info_idx AS mi_idx2,
            movie_link AS ml,
            title AS t1,
            title AS t2
        WHERE cn1.country_code != '[us]'
        AND it1.info = 'rating'
        AND it2.info = 'rating'
        AND kt1.kind IN ('tv series',
                        'episode')
        AND kt2.kind IN ('tv series',
                        'episode')
        AND lt.link IN ('sequel',
                        'follows',
                        'followed by')
        AND mi_idx2.info < '3.5'
        AND t2.production_year BETWEEN 2000 AND 2010
        AND lt.id = ml.link_type_id
        AND t1.id = ml.movie_id
        AND t2.id = ml.linked_movie_id
        AND it1.id = mi_idx1.info_type_id
        AND t1.id = mi_idx1.movie_id
        AND kt1.id = t1.kind_id
        AND cn1.id = mc1.company_id
        AND t1.id = mc1.movie_id
        AND ml.movie_id = mi_idx1.movie_id
        AND ml.movie_id = mc1.movie_id
        AND mi_idx1.movie_id = mc1.movie_id
        AND it2.id = mi_idx2.info_type_id
        AND t2.id = mi_idx2.movie_id
        AND kt2.id = t2.kind_id
        AND cn2.id = mc2.company_id
        AND t2.id = mc2.movie_id
        AND ml.linked_movie_id = mi_idx2.movie_id
        AND ml.linked_movie_id = mc2.movie_id
        AND mi_idx2.movie_id = mc2.movie_id;
        """

        jg = JoinGraph(query)
        self.assertIsInstance(jg, JoinGraph)

        jg.add_join_by_condition(('cn1.id', 'mc1.company_id'))
        # print(jg.to_pg_hint_plan())

        PSTEncoder.encode(jg)
        import code; code.interact(local=dict(globals(), **locals()))


if __name__ == '__main__':
    unittest.main()