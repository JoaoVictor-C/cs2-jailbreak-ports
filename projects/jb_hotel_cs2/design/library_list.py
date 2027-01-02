"""Furniture and materials for the hotel, made by artists, from polyhaven.com. All CC0: free for everything, also in a public repo and on the Workshop.
MODELS: name = (triangles at most, picture size, collision). Collision: number of layers of convex bodies from the floor up, 0 = none (small things, things on walls). A fourth value = only the parts of the file whose name ends like this"""
MODELS = dict(
    vintage_grandfather_clock_01=(9000, "1k", 3), mantel_clock_01=(6000, "1k", 0), Chandelier_01=(14000, "1k", 0), Chandelier_02=(12000, "1k", 0), Chandelier_03=(14000, "1k", 0),
    ornate_mirror_01=(7000, "1k", 0), Sofa_01=(4200, "1k", 2), ArmChair_01=(5700, "1k", 2), Ottoman_01=(4300, "1k", 1), GothicBed_01=(11000, "1k", 2), ClassicConsole_01=(6000, "1k", 1), ClassicNightstand_01=(2100, "1k", 1),
    brass_vase_01=(5000, "1k", 0), brass_vase_03=(2000, "1k", 0), marble_bust_01=(8000, "1k", 0), fancy_picture_frame_01=(1000, "1k", 0), fancy_picture_frame_02=(6000, "1k", 0), vintage_suitcase=(8000, "1k", 1),
    potted_plant_01=(16000, "1k", 0), potted_plant_02=(14000, "1k", 0), wine_bottles_01=(7000, "1k", 0), brass_candleholders=(9000, "1k", 0), antique_ceramic_vase_01=(4000, "1k", 0), book_encyclopedia_set_01=(6000, "1k", 0),
    coffee_table_round_01=(4100, "1k", 1), GothicCabinet_01=(9000, "1k", 1), GothicCommode_01=(4000, "1k", 1), vintage_telephone_wall_clock=(6000, "1k", 0), dining_chair_02=(6000, "1k", 2), horse_statue_01=(6000, "1k", 0), chess_set=(12000, "1k", 0),
    pachira_aquatica_01=(20600, "1k", 0, "_c"), tea_set_01=(9000, "1k", 0), brass_goblets=(5000, "1k", 0))
TEXTURES = dict(marble_01="2k", velour_velvet="1k", herringbone_parquet="2k", european_walnut_veneer_04="2k", floral_jacquard="1k", black_walnut_veneer_01="1k", diagonal_parquet="2k")
