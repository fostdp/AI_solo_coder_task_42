import sqlite3
import random
from datetime import datetime
from config import Config

def migrate_db():
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('PRAGMA table_info(words)')
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'word_length' not in columns:
            print('正在添加 word_length 字段...')
            cursor.execute('ALTER TABLE words ADD COLUMN word_length INTEGER DEFAULT 0')
            cursor.execute('UPDATE words SET word_length = LENGTH(word)')
            print('word_length 字段添加完成！')
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leaderboard (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                duration_seconds INTEGER NOT NULL,
                hints_used INTEGER NOT NULL,
                score INTEGER DEFAULT 0,
                completed_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print('排行榜表创建完成！')
    except sqlite3.OperationalError:
        pass
    
    conn.commit()
    conn.close()

def init_db():
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS words (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word TEXT NOT NULL UNIQUE,
            definition TEXT NOT NULL,
            difficulty TEXT DEFAULT 'medium',
            word_length INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leaderboard (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            duration_seconds INTEGER NOT NULL,
            hints_used INTEGER NOT NULL,
            score INTEGER DEFAULT 0,
            completed_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    default_words = [
        ('castle', 'a large building fortified against attack, residence of a king or noble', 'medium'),
        ('dungeon', 'a dark underground prison in a castle', 'medium'),
        ('sword', 'a weapon with a long metal blade and a hilt', 'easy'),
        ('dragon', 'a large mythical monster with wings and claws', 'easy'),
        ('treasure', 'a quantity of gold, silver, jewels, or other valuable items', 'easy'),
        ('adventure', 'an unusual and exciting or daring experience', 'medium'),
        ('mystery', 'something that is difficult or impossible to understand or explain', 'medium'),
        ('quest', 'a long or arduous search for something', 'medium'),
        ('hero', 'a person admired for courage, outstanding achievements, or noble qualities', 'easy'),
        ('magic', 'the power of apparently influencing events by using mysterious forces', 'easy'),
        ('ancient', 'belonging to the very distant past', 'medium'),
        ('legend', 'a traditional story sometimes popularly regarded as historical', 'medium'),
        ('riddle', 'a question or statement intentionally phrased to require ingenuity to ascertain answer', 'hard'),
        ('puzzle', 'a game, toy, or problem designed to test ingenuity or knowledge', 'easy'),
        ('labyrinth', 'a complicated irregular network of passages or paths', 'hard'),
        ('trap', 'a device or enclosure designed to catch and retain animals', 'easy'),
        ('key', 'a small piece of shaped metal with incisions cut to fit the wards of a particular lock', 'easy'),
        ('map', 'a diagrammatic representation of an area of land or sea showing physical features', 'easy'),
        ('torch', 'a portable means of illumination such as a stick or piece of wood with one end lit and burning', 'easy'),
        ('shield', 'a broad piece of metal or other material carried on the arm to stop blows', 'easy'),
        ('king', 'the male ruler of an independent state, especially one who inherits the position by right of birth', 'easy'),
        ('queen', 'the female ruler of an independent state, especially one who inherits the position by right of birth', 'easy'),
        ('knight', 'a man who served his sovereign or lord as a mounted soldier in armor', 'medium'),
        ('armor', 'the metal coverings formerly worn by soldiers or warriors to protect the body in battle', 'medium'),
        ('bow', 'a weapon for shooting arrows, typically made of a curved piece of wood', 'easy'),
        ('arrow', 'a weapon consisting of a thin pointed stick with a sharp tip', 'medium'),
        ('horse', 'a large plant-eating domesticated mammal with solid hoofs and a flowing mane and tail', 'easy'),
        ('food', 'any nutritious substance that people or animals eat or drink or that plants absorb in order to maintain life and growth', 'easy'),
        ('water', 'a colorless, transparent, odorless liquid that forms the seas, lakes, rivers, and rain', 'easy'),
        ('fire', 'the process of combustion of inflammable materials producing heat and light and (often) smoke', 'easy'),
        ('stone', 'hard solid non-metallic mineral matter of which rock is made', 'easy'),
        ('wood', 'the hard fibrous material that forms the main substance of the trunk or branches of a tree or shrub', 'easy'),
        ('gold', 'a yellow precious metal, the chemical element of atomic number 79', 'easy'),
        ('silver', 'a precious shiny grayish-white metal, the chemical element of atomic number 47', 'easy'),
        ('crown', 'a circular ornamental headdress worn by a monarch as a symbol of authority', 'easy'),
        ('gem', 'a precious or semi-precious stone, especially when cut and polished or engraved', 'easy'),
        ('ruby', 'a precious stone consisting of a corundum that is typically red', 'easy'),
        ('diamond', 'a precious stone consisting of a clear and typically colorless crystalline form of pure carbon', 'medium'),
        ('emerald', 'a bright green precious stone consisting of a variety of beryl', 'medium'),
        ('throne', 'the chair of state for a monarch, bishop, or similar figure', 'medium'),
        ('palace', 'the official residence of a sovereign, archbishop, bishop, or other exalted person', 'medium'),
        ('village', 'a group of houses and associated buildings, larger than a hamlet and smaller than a town', 'medium'),
        ('forest', 'a large area covered chiefly with trees and undergrowth', 'easy'),
        ('mountain', 'a large natural elevation of the earths surface rising abruptly from the surrounding level', 'medium'),
        ('river', 'a large natural stream of water flowing in a channel to the sea, a lake, or another such stream', 'easy'),
        ('valley', 'a low area of land between hills or mountains, typically with a river or stream flowing through it', 'medium'),
        ('cave', 'a natural underground space large enough for a human to enter', 'easy'),
        ('bridge', 'a structure carrying a road, path, railroad, or canal across a river, ravine, road, railroad, or other obstacle', 'medium'),
        ('door', 'a movable barrier used to close off an entrance, typically consisting of a panel that swings on hinges or that slides or rotates', 'easy'),
        ('window', 'an opening in the wall or roof of a building or vehicle that is fitted with glass or other transparent material in a frame to admit light or air and allow people to see out', 'medium'),
        ('wall', 'a continuous vertical brick or stone structure that encloses or divides an area of land', 'easy'),
        ('roof', 'the structure forming the upper covering of a building or vehicle', 'easy'),
        ('floor', 'the lower surface of a room, on which one may walk', 'easy'),
        ('chair', 'a separate seat for one person, typically with a back and four legs', 'easy'),
        ('table', 'a piece of furniture with a flat top and one or more legs, providing a level surface on which objects may be placed', 'easy'),
        ('bed', 'a piece of furniture for sleep or rest, typically a framework with a mattress', 'easy'),
        ('book', 'a written or printed work consisting of pages glued or sewn together along one side and bound in covers', 'easy'),
        ('pen', 'an instrument for writing or drawing with ink', 'easy'),
        ('paper', 'material manufactured in thin sheets from the pulp of wood or other fibrous substances, used for writing, drawing, or printing on, or as wrapping material', 'easy'),
        ('lamp', 'a device for giving light, either one consisting of an electric bulb together with its holder and shade or cover, or one burning gas or a liquid and consisting of a wick or mantle and a glass shade', 'easy'),
        ('mirror', 'a surface, typically of glass coated with a metal amalgam, that reflects a clear image', 'medium'),
        ('clock', 'a mechanical or electrical device for measuring time, indicating hours, minutes, and sometimes seconds, typically by hands on a round dial or by displayed figures', 'easy'),
        ('coin', 'a flat, typically round piece of metal with an official stamp, used as money', 'easy'),
        ('bag', 'a flexible container with an opening at the top, used especially for carrying items', 'easy'),
        ('box', 'a container with a flat base and sides, typically square or rectangular and having a lid', 'easy'),
        ('pot', 'a rounded or cylindrical container, typically of metal, used for cooking', 'easy'),
        ('cup', 'a small bowl-shaped container for drinking from, typically having a handle', 'easy'),
        ('plate', 'a flat dish, typically circular and made of china, from which food is eaten or served', 'easy'),
        ('spoon', 'an implement consisting of a small, shallow oval or round bowl on a long handle, used for eating, stirring, and serving food', 'easy'),
        ('fork', 'an implement with two or more prongs used for lifting food to the mouth or holding it when cutting', 'easy'),
        ('knife', 'an instrument composed of a blade fixed into a handle, used for cutting or as a weapon', 'easy'),
        ('hat', 'a shaped covering for the head worn for warmth, as a fashion item, or as part of a uniform', 'easy'),
        ('coat', 'an outer garment with sleeves, worn outdoors', 'easy'),
        ('shoe', 'a covering for the foot, typically made of leather, having a sturdy sole and not reaching above the ankle', 'easy'),
        ('glove', 'a covering for the whole hand, having separate sections for each finger and the thumb', 'easy'),
        ('ring', 'a small circular band, typically of precious metal and often set with one or more gemstones, worn on a finger as an ornament or a token of marriage, engagement, or authority', 'easy'),
        ('necklace', 'an ornamental chain or string of beads, jewels, or links worn around the neck', 'medium'),
        ('bracelet', 'an ornamental band, chain, or clasp worn on the wrist', 'medium'),
        ('scarf', 'a piece of fabric worn around the neck or head for warmth or decoration', 'easy'),
        ('belt', 'a strip of leather or other material worn, typically around the waist, to support or hold in clothes or to carry weapons', 'easy'),
        ('boot', 'a sturdy item of footwear covering the foot and the ankle and lower part of the leg', 'easy'),
        ('cape', 'a sleeveless outdoor garment that hangs loosely from the shoulders', 'easy'),
        ('helmet', 'a hard or padded protective hat, various types worn by soldiers, motorcyclists, sports players, and others', 'medium'),
        ('staff', 'a long stick used as a support when walking or climbing or as a weapon', 'easy'),
        ('wand', 'a thin, light hand-held rod, especially one used by a magician or conjuror', 'easy'),
        ('potion', 'a liquid with healing, magical, or poisonous properties', 'medium'),
        ('spell', 'a form of words used as a magical charm or incantation', 'easy'),
        ('curse', 'a solemn utterance intended to invoke a supernatural power to inflict harm or punishment on someone or something', 'medium'),
        ('blessing', 'Gods favor and protection', 'medium'),
        ('prayer', 'a solemn request for help or expression of thanks addressed to God or an object of worship', 'medium'),
        ('altar', 'a table or flat-topped block used as the focus for a religious ritual, especially for making sacrifices or offerings to a deity', 'medium'),
        ('temple', 'a building devoted to the worship, or regarded as the dwelling place, of a god or gods or other objects of religious reverence', 'medium'),
        ('church', 'a building used for public Christian worship', 'easy'),
        ('monastery', 'a building or buildings occupied by a community of monks living under religious vows', 'hard'),
        ('tower', 'a tall, narrow building, either freestanding or forming part of a building such as a church or castle', 'easy'),
        ('moat', 'a deep, wide ditch surrounding a castle, fort, or town, typically filled with water and intended as a defense against attack', 'medium'),
        ('dagger', 'a short knife with a pointed and edged blade, used as a weapon', 'medium'),
        ('spear', 'a weapon with a pointed tip, typically of steel, and a long shaft, used for thrusting or throwing', 'easy'),
        ('axe', 'a tool typically used for chopping wood, usually a steel blade attached at a right angle to a wooden handle', 'easy'),
        ('spy', 'a person who secretly collects and reports information on the activities, movements, and plans of an enemy or competitor', 'easy'),
        ('trader', 'a person who buys and sells goods, currency, or stocks', 'easy'),
        ('merchant', 'a person or company involved in wholesale trade, especially one dealing with foreign countries or supplying goods to a particular trade', 'medium'),
        ('smith', 'a worker in metal', 'easy'),
        ('cook', 'a person who prepares and cooks food, especially as a job or in a specified way', 'easy'),
        ('baker', 'a person who makes bread and cakes, especially as a trade', 'easy'),
        ('inn', 'a pub, typically one in the country, in some cases providing accommodation', 'easy'),
        ('market', 'a regular gathering of people for the purchase and sale of provisions, livestock, and other commodities', 'easy'),
        ('shop', 'a place where goods are sold; a store', 'easy'),
        ('farm', 'an area of land and its buildings used for growing crops and rearing animals, typically under the control of one owner or manager', 'easy'),
        ('field', 'an area of open land, especially one planted with crops or pasture, typically bounded by hedges or fences', 'easy'),
        ('harvest', 'the process or period of gathering in crops', 'medium'),
        ('crop', 'a cultivated plant that is grown as food, especially a grain, fruit, or vegetable', 'easy'),
        ('bread', 'food made of flour, water, and yeast or another leavening agent, mixed together and baked', 'easy'),
        ('meat', 'the flesh of an animal, typically a mammal or bird, as food', 'easy'),
        ('fish', 'a limbless cold-blooded vertebrate animal with gills and fins and living wholly in water', 'easy'),
        ('egg', 'an oval or round object laid by a female bird, reptile, fish, or invertebrate, usually containing a developing embryo', 'easy'),
        ('milk', 'an opaque white fluid rich in fat and protein, secreted by female mammals for the nourishment of their young', 'easy'),
        ('cheese', 'a food made from the pressed curds of milk', 'easy'),
        ('honey', 'a sweet, sticky yellowish-brown fluid made by bees and other insects from nectar collected from flowers', 'easy'),
        ('salt', 'a white crystalline substance that gives seawater its characteristic taste and is used for seasoning or preserving food', 'easy'),
        ('wine', 'an alcoholic drink made from fermented grape juice', 'easy'),
        ('beer', 'an alcoholic drink made from yeast-fermented malt flavored with hops', 'easy'),
        ('oil', 'a viscous liquid derived from petroleum, especially for use as a fuel or lubricant', 'easy'),
        ('fruit', 'the sweet and fleshy product of a tree or other plant that contains seed and can be eaten as food', 'easy'),
        ('apple', 'the round fruit of a tree of the rose family, which typically has thin red or green skin and crisp flesh', 'easy'),
        ('orange', 'a round juicy citrus fruit with a tough bright reddish-yellow rind', 'easy'),
        ('grape', 'a berry, typically green (classified as white), purple, red, or black, growing in clusters on a vine, eaten as fruit, and used in making wine', 'easy'),
        ('vegetable', 'a plant or part of a plant used as food, typically as accompaniment to meat or fish, such as a cabbage, potato, carrot, or bean', 'medium'),
        ('potato', 'a starchy plant tuber that is one of the most important food crops, cooked and eaten as a vegetable', 'easy'),
        ('carrot', 'a tapering orange-colored root eaten as a vegetable', 'easy'),
        ('onion', 'an edible bulb with a pungent taste and smell, composed of several concentric layers, used in cooking', 'easy'),
        ('tomato', 'a glossy red, or occasionally yellow, pulpy edible fruit that is typically eaten as a vegetable or in salad', 'easy'),
        ('bean', 'an edible seed, typically kidney-shaped, growing in long pods on certain leguminous plants', 'easy'),
        ('mushroom', 'a fungal growth that typically takes the form of a domed cap on a stalk, with gills on the underside of the cap', 'medium'),
        ('tree', 'a woody perennial plant, typically having a single stem or trunk growing to a considerable height and bearing lateral branches at some distance from the ground', 'easy'),
        ('oak', 'a large tree typically with lobed leaves and hard durable wood, native to north temperate regions', 'easy'),
        ('flower', 'the seed-bearing part of a plant, consisting of reproductive organs that are typically surrounded by a brightly colored corolla and a green calyx', 'easy'),
        ('rose', 'a prickly bush or shrub that typically bears red, pink, yellow, or white fragrant flowers, native to north temperate regions', 'easy'),
        ('grass', 'vegetation consisting of typically short plants with long, narrow leaves, growing wild or cultivated on lawns and pasture, and as a fodder crop', 'easy'),
        ('seed', 'a flowering plants unit of reproduction, capable of developing into another such plant', 'easy'),
        ('leaf', 'a flattened structure of a higher plant, typically green and bladelike, that is attached to a stem directly or via a stalk', 'easy'),
        ('branch', 'a part of a tree that grows out from the trunk or from a bough', 'easy'),
        ('log', 'a part of the trunk or a large branch of a tree that has fallen or been cut', 'easy'),
        ('coal', 'a combustible black or dark brown rock consisting mainly of carbonized plant matter, found mainly in underground deposits and widely used as fuel', 'easy'),
        ('iron', 'a strong, hard magnetic silvery-gray metal, the chemical element of atomic number 26', 'easy'),
        ('steel', 'a hard, strong, gray or bluish-gray alloy of iron with carbon and usually other elements, used extensively as a structural and fabricating material', 'easy'),
        ('copper', 'a reddish-brown metal, the chemical element of atomic number 29', 'easy'),
        ('bronze', 'an alloy of copper and tin, sometimes with other elements', 'medium'),
        ('brass', 'a yellow alloy of copper and zinc', 'easy'),
        ('crystal', 'a piece of a homogeneous solid substance having a natural geometrically regular form with symmetrically arranged plane faces', 'medium'),
        ('glass', 'a hard, brittle substance, typically transparent or translucent, made by fusing sand with soda, lime, and sometimes other ingredients and cooling rapidly', 'easy'),
        ('clay', 'a stiff, sticky fine-grained earth, typically yellow, red, or bluish-gray in color and often forming an impermeable layer in the soil', 'easy'),
        ('brick', 'a small rectangular block typically made of fired or sun-dried clay, used in building', 'easy'),
        ('medicine', 'a substance or preparation used in treating disease', 'medium'),
        ('drug', 'a medicine or other substance which has a physiological effect when ingested or otherwise introduced into the body', 'easy'),
        ('poison', 'a substance that is capable of causing the illness or death of a living organism when introduced or absorbed', 'medium'),
        ('heal', 'cause a wound, injury, or person to become sound or healthy again', 'easy'),
        ('cure', 'relieve (a person or animal) of the symptoms of a disease or condition', 'easy'),
        ('pain', 'highly unpleasant physical sensation caused by illness or injury', 'easy'),
        ('wound', 'an injury to living tissue caused by a cut, blow, or other impact, typically one in which the skin is cut or broken', 'easy'),
        ('scar', 'a mark left on the skin or within body tissue where a wound, burn, or sore has not healed completely and fibrous connective tissue has developed', 'easy'),
        ('healthy', 'in a good physical or mental condition; in good health', 'easy'),
        ('sick', 'affected by physical or mental illness', 'easy'),
        ('strong', 'having the power to move heavy weights or perform other physically demanding tasks', 'easy'),
        ('weak', 'lacking the power to perform physically demanding tasks; lacking physical strength and energy', 'easy'),
        ('sleep', 'a condition of body and mind such as that which typically recurs for several hours every night', 'easy'),
        ('dream', 'a series of thoughts, images, and sensations occurring in a persons mind during sleep', 'easy'),
        ('memory', 'the faculty by which the mind stores and remembers information', 'medium'),
        ('knowledge', 'facts, information, and skills acquired by a person through experience or education', 'medium'),
        ('wisdom', 'the quality of having experience, knowledge, and good judgment; the quality of being wise', 'medium'),
        ('skill', 'the ability to do something well; expertise', 'easy'),
        ('talent', 'natural aptitude or skill', 'easy'),
        ('power', 'the ability or capacity to do something or act in a particular way', 'easy'),
        ('strength', 'the quality or state of being physically strong', 'easy'),
        ('courage', 'the ability to do something that frightens one; bravery', 'medium'),
        ('fear', 'an unpleasant emotion caused by the belief that someone or something is dangerous, likely to cause pain, or a threat', 'easy'),
        ('anger', 'a strong feeling of annoyance, displeasure, or hostility', 'easy'),
        ('joy', 'a feeling of great pleasure and happiness', 'easy'),
        ('happiness', 'the state of being happy', 'medium'),
        ('sadness', 'the condition or quality of being sad', 'medium'),
        ('love', 'an intense feeling of deep affection', 'easy'),
        ('hate', 'feel intense or passionate dislike for (someone)', 'easy'),
        ('hope', 'a feeling of expectation and desire for a certain thing to happen', 'easy'),
        ('trust', 'firm belief in the reliability, truth, ability, or strength of someone or something', 'easy'),
        ('faith', 'complete trust or confidence in someone or something', 'easy'),
        ('spirit', 'the non-physical part of a person which is the seat of emotions and character; the soul', 'medium'),
        ('soul', 'the spiritual or immaterial part of a human being or animal, regarded as immortal', 'easy'),
        ('ghost', 'an apparition of a dead person which is believed to appear or become manifest to the living', 'easy'),
        ('demon', 'an evil spirit or devil, especially one thought to possess a person or act as a tormentor in hell', 'easy'),
        ('devil', 'the supreme spirit of evil; Satan', 'easy'),
        ('angel', 'a spiritual being believed to act as an attendant, agent, or messenger of God', 'easy'),
        ('fairy', 'a small imaginary being of human form that has magical powers, especially a female one', 'easy'),
        ('elf', 'a supernatural creature of folk tales, typically represented as a small, elusive figure in human form with pointed ears, magical powers, and a capricious nature', 'easy'),
        ('dwarf', 'a member of a mythical race of short, stocky humanlike creatures who are generally skilled in mining and metalworking', 'easy'),
        ('giant', 'an imaginary or mythical being of human form but superhuman size', 'easy'),
        ('troll', 'a supernatural creature depicted as either giant or dwarf, typically living in caves or under bridges', 'medium'),
        ('goblin', 'a mischievous, ugly, dwarf-like creature of folklore', 'medium'),
        ('orc', 'a member of an imaginary race of humanlike creatures, characterized as ugly, warlike, and malevolent', 'easy'),
        ('serpent', 'a large snake', 'easy'),
        ('snake', 'a long limbless reptile which has no eyelids, a short tail, and jaws that are capable of considerable extension', 'easy'),
        ('lizard', 'a reptile that typically has a long body and tail, four legs, movable eyelids, and a rough, scaly, or spiny skin', 'easy'),
        ('frog', 'a tailless amphibian with a short squat body, moist smooth skin, and very long hind legs for leaping', 'easy'),
        ('turtle', 'a slow-moving reptile, enclosed in a scaly or leathery domed shell into which it can retract its head and thick legs', 'easy'),
        ('bird', 'a warm-blooded egg-laying vertebrate distinguished by the possession of feathers, wings, and a beak', 'easy'),
        ('eagle', 'a large bird of prey with a massive hooked bill and long broad wings, renowned for its keen sight and powerful flight', 'easy'),
        ('owl', 'a nocturnal bird of prey with large forward-facing eyes surrounded by facial disks, a hooked beak, and typically a loud hooting call', 'easy'),
        ('crow', 'a large perching bird with mostly glossy black plumage, a heavy bill, and a raucous voice', 'easy'),
        ('bat', 'an implement with a handle and a solid surface, typically of wood, used for hitting the ball in games', 'easy'),
        ('insect', 'a small arthropod animal that has six legs and generally one or two pairs of wings', 'easy'),
        ('bee', 'a honeybee', 'easy'),
        ('spider', 'an eight-legged predatory arachnid with an unsegmented body consisting of a fused head and thorax and a rounded abdomen', 'easy'),
        ('web', 'a silken structure a spider builds using silk secreted from the spinnerets at the end of its abdomen', 'easy'),
        ('moss', 'a small flowerless green plant that lacks true roots, growing in low carpets or rounded cushions in damp habitats', 'easy'),
        ('fungus', 'any of a group of spore-producing organisms feeding on organic matter, including molds, yeast, mushrooms, and toadstools', 'medium'),
        ('dust', 'fine, dry powder consisting of tiny particles of earth or waste matter lying on the ground or on surfaces or carried in the air', 'easy'),
        ('mud', 'soft, sticky matter resulting from the mixing of earth and water', 'easy'),
        ('sand', 'a loose granular substance, typically pale yellowish brown, resulting from the erosion of siliceous and other rocks and forming a major constituent of beaches, riverbeds, the seabed, and deserts', 'easy'),
        ('desert', 'a waterless, desolate area of land with little or no vegetation, typically one covered with sand', 'easy'),
        ('oasis', 'a fertile spot in a desert where water is found', 'medium'),
        ('beach', 'a pebbly or sandy shore, especially by the ocean between high- and low-water marks', 'easy'),
        ('sea', 'the expanse of salt water that covers most of the earths surface and surrounds its landmasses', 'easy'),
        ('ocean', 'a very large expanse of sea, in particular each of the main areas into which the sea is divided geographically', 'easy'),
        ('wave', 'a long body of water curling into an arched form and breaking on the shore', 'easy'),
        ('lake', 'a large body of water surrounded by land', 'easy'),
        ('pond', 'a small body of still water formed naturally or by hollowing or embanking', 'easy'),
        ('island', 'a piece of land surrounded by water', 'easy'),
        ('sky', 'the region of the atmosphere and outer space seen from the earth', 'easy'),
        ('sun', 'the star around which the earth orbits', 'easy'),
        ('moon', 'the natural satellite of the earth, visible (chiefly at night) by reflected light from the sun', 'easy'),
        ('star', 'a fixed luminous point in the night sky that is a large, remote incandescent body like the sun', 'easy'),
        ('planet', 'a celestial body moving in an elliptical orbit around a star', 'medium'),
        ('earth', 'the planet on which we live; the world', 'easy'),
        ('world', 'the earth, together with all of its countries, peoples, and natural features', 'easy'),
        ('cloud', 'a visible mass of condensed water vapor floating in the atmosphere, typically high above the ground', 'easy'),
        ('rain', 'moisture condensed from the atmosphere that falls visibly in separate drops', 'easy'),
        ('storm', 'a violent disturbance of the atmosphere with strong winds and usually rain, thunder, lightning, or snow', 'easy'),
        ('thunder', 'the loud rumbling or crashing noise heard after a lightning flash due to expansion of rapidly heated air', 'easy'),
        ('lightning', 'the occurrence of a natural electrical discharge of very short duration and high voltage between a cloud and the ground or within a cloud', 'medium'),
        ('wind', 'the perceptible natural movement of the air, especially in the form of a current of air blowing from a particular direction', 'easy'),
        ('snow', 'atmospheric water vapor frozen into ice crystals and falling in light white flakes or lying on the ground as a white layer', 'easy'),
        ('ice', 'frozen water, a brittle transparent crystalline solid', 'easy'),
        ('cold', 'of or at a low or relatively low temperature, especially when compared with the human body', 'easy'),
        ('hot', 'having a high degree of heat or a high temperature', 'easy'),
        ('warm', 'of or at a fairly or comfortably high temperature', 'easy'),
        ('weather', 'the state of the atmosphere at a place and time as regards heat, dryness, sunshine, wind, rain, etc.', 'easy'),
        ('season', 'each of the four divisions of the year (spring, summer, autumn, and winter) marked by particular weather patterns and daylight hours, resulting from the earths changing position with regard to the sun', 'easy'),
        ('spring', 'the season after winter and before summer, in which vegetation begins to appear', 'easy'),
        ('summer', 'the warmest season of the year, in the northern hemisphere from June to August and in the southern hemisphere from December to February', 'easy'),
        ('autumn', 'the season after summer and before winter, in the northern hemisphere from September to November and in the southern hemisphere from March to May', 'medium'),
        ('winter', 'the coldest season of the year, in the northern hemisphere from December to February and in the southern hemisphere from June to August', 'easy'),
        ('year', 'the time taken by the earth to make one revolution around the sun', 'easy'),
        ('month', 'each of the twelve named periods into which a year is divided', 'easy'),
        ('week', 'a period of seven days', 'easy'),
        ('day', 'a period of twenty-four hours as a unit of time, reckoned from one midnight to the next', 'easy'),
        ('hour', 'a period of time equal to a twenty-fourth part of a day and night and divided into 60 minutes', 'easy'),
        ('minute', 'a period of time equal to sixty seconds or a sixtieth of an hour', 'easy'),
        ('time', 'the indefinite continued progress of existence and events in the past, present, and future regarded as a whole', 'easy'),
        ('first', 'coming before all others in time or order; earliest; 1st', 'easy'),
        ('second', 'constituting number two in a sequence; coming after the first in time or order; 2nd', 'easy'),
        ('third', 'constituting number three in a sequence; coming after the second and before the fourth; 3rd', 'easy'),
        ('fourth', 'constituting number four in a sequence; coming after the third and before the fifth; 4th', 'easy'),
        ('fifth', 'constituting number five in a sequence; coming after the fourth and before the sixth; 5th', 'easy'),
        ('last', 'coming after all others in time or order; final', 'easy'),
        ('next', 'coming immediately after the present one in order, rank, or space', 'easy'),
        ('final', 'coming at the end of a series', 'easy'),
        ('middle', 'at an equal distance from the extremities of something; central', 'easy'),
        ('center', 'the middle point of a circle or sphere, equidistant from every point on the circumference or surface', 'easy'),
        ('inside', 'the inner side or surface of something', 'easy'),
        ('outside', 'the external side or surface of something', 'easy'),
        ('above', 'in extended space over and not touching', 'easy'),
        ('below', 'at a lower level or layer than', 'easy'),
        ('under', 'extending or directly below', 'easy'),
        ('over', 'extending directly upward from', 'easy'),
        ('up', 'from a lower to a higher point', 'easy'),
        ('down', 'toward or in a lower position', 'easy'),
        ('left', 'on, toward, or relating to the side of a human body or of anything that is regarded as the west when the person or thing is facing north', 'easy'),
        ('right', 'on, toward, or relating to the side of a human body or of anything that is regarded as the east when the person or thing is facing north', 'easy'),
        ('front', 'the side or part of an object that presents itself to view or that is normally seen or used first; the most forward part', 'easy'),
        ('back', 'the rear surface of the human body from the shoulders to the hips', 'easy'),
        ('behind', 'at or to the far side of (something), typically so as to be hidden by it', 'easy'),
        ('before', 'during the period of time preceding (a particular event or time)', 'easy'),
        ('after', 'in the time following (an event or another period of time)', 'easy'),
        ('between', 'at, into, or across the space separating (two objects or regions)', 'easy'),
        ('among', 'surrounded by; in the company of', 'easy'),
        ('around', 'located or situated on every side', 'easy'),
        ('about', 'on the subject of; concerning', 'easy'),
        ('near', 'at or to a short distance away from (a place)', 'easy'),
        ('far', 'at, to, or by a great distance', 'easy'),
        ('close', 'only a short distance away or apart in space or time', 'easy'),
        ('away', 'at or to a distance from the place in question, a person, or an object', 'easy'),
        ('here', 'in, at, or to this place or position', 'easy'),
        ('there', 'in, at, or to that place or position', 'easy'),
        ('home', 'the place where one lives permanently, especially as a member of a family or household', 'easy'),
        ('house', 'a building for human habitation, especially one that is lived in by a family or small group of people', 'easy'),
        ('room', 'space that can be occupied or where something can be done', 'easy'),
        ('hall', 'the room or space just inside the front entrance of a house or apartment building', 'easy'),
        ('kitchen', 'a room or area where food is prepared and cooked', 'medium'),
        ('garden', 'a piece of ground, often near a house, used for growing flowers, fruit, or vegetables', 'easy'),
        ('yard', 'a piece of ground adjoining a house, used for growing flowers or vegetables or for recreation', 'easy'),
        ('gate', 'a hinged barrier used to close an opening in a wall, fence, or hedge', 'easy'),
        ('fence', 'a barrier, railing, or other upright structure, typically of wood or wire, enclosing an area of ground to mark a boundary, control access, or prevent escape', 'easy'),
        ('path', 'a way or track laid down for walking or made by continual treading', 'easy'),
        ('road', 'a wide way leading from one place to another, especially one with a specially prepared surface that vehicles can use', 'easy'),
        ('street', 'a public road in a city, town, or village, typically with houses and buildings on one or both sides', 'easy'),
        ('city', 'a large town', 'easy'),
        ('town', 'a built-up area with a name, defined boundaries, and local government, that is larger than a village and generally smaller than a city', 'easy'),
        ('country', 'a nation with its own government, occupying a particular territory', 'easy'),
        ('land', 'the part of the earths surface that is not covered by water', 'easy'),
        ('air', 'the invisible gaseous substance surrounding the earth, a mixture mainly of oxygen and nitrogen', 'easy'),
        ('smoke', 'a visible suspension of carbon or other particles in air, typically one emitted from a burning substance', 'easy'),
        ('flame', 'a hot glowing body of ignited gas that is generated by something on fire', 'easy'),
        ('heat', 'the quality of being hot; high temperature', 'easy'),
        ('light', 'the natural agent that stimulates sight and makes things visible', 'easy'),
        ('sound', 'vibrations that travel through the air or another medium and can be heard when they reach a persons or animals ear', 'easy'),
        ('noise', 'a sound, especially one that is loud or unpleasant or that causes disturbance', 'easy'),
        ('music', 'vocal or instrumental sounds (or both) combined in such a way as to produce beauty of form, harmony, and expression of emotion', 'easy'),
        ('song', 'a short poem or other set of words set to music or meant to be sung', 'easy'),
        ('dance', 'move rhythmically to music, typically following a set sequence of steps', 'easy'),
        ('play', 'engage in activity for enjoyment and recreation rather than a serious or practical purpose', 'easy'),
        ('game', 'a form of play or sport, especially a competitive one played according to rules and decided by skill, strength, or luck', 'easy'),
        ('sport', 'an activity involving physical exertion and skill in which an individual or team competes against another or others for entertainment', 'easy'),
        ('fight', 'take part in a violent struggle involving the exchange of physical blows or the use of weapons', 'easy'),
        ('war', 'a state of armed conflict between different nations or states or different groups within a nation or state', 'easy'),
        ('peace', 'freedom from disturbance; tranquility', 'easy'),
        ('battle', 'a sustained fight between large, organized armed forces', 'easy'),
        ('attack', 'take aggressive action against (a place or enemy forces) with weapons or armed force', 'easy'),
        ('defend', 'resist an attack made on (someone or something); protect from harm or danger', 'easy'),
        ('win', 'be successful or victorious in (a contest or conflict)', 'easy'),
        ('lose', 'be deprived of or cease to have or retain (something)', 'easy'),
        ('victory', 'an act of defeating an enemy or opponent in a battle, game, or other competition', 'easy'),
        ('defeat', 'win a victory over (someone) in a battle or other contest; overcome or beat', 'easy'),
        ('prize', 'a thing given as a reward to the winner of a competition or in recognition of outstanding achievement', 'easy'),
        ('reward', 'a thing given in recognition of ones service, effort, or achievement', 'easy'),
        ('gift', 'a thing given willingly to someone without payment; a present', 'easy'),
        ('present', 'existing or occurring now', 'easy'),
        ('offer', 'present or proffer (something) for (someone) to accept or reject as desired', 'easy'),
        ('give', 'freely transfer the possession of (something) to (someone); hand over to', 'easy'),
        ('take', 'lay hold of (something) with ones hands; reach for and hold', 'easy'),
        ('hold', 'grasp, carry, or support with ones arms or hands', 'easy'),
        ('carry', 'support and move (someone or something) from one place to another', 'easy'),
        ('bring', 'take or go with (someone or something) to a place', 'easy'),
        ('send', 'cause to go or be taken to a particular destination', 'easy'),
        ('receive', 'get or be given (something)', 'easy'),
        ('buy', 'obtain in exchange for payment', 'easy'),
        ('sell', 'give or hand over (something) in exchange for money', 'easy'),
        ('pay', 'give (someone) money that is due for work done, goods received, or a debt incurred', 'easy'),
        ('cost', '(of an object or action) require the payment of (a specified sum of money) before it can be acquired or done', 'easy'),
        ('price', 'the amount of money expected, required, or given in payment for something', 'easy'),
        ('money', 'a current medium of exchange in the form of coins and banknotes; coins and banknotes collectively', 'easy'),
        ('cash', 'money in coins or notes, as distinct from checks, money orders, or credit', 'easy'),
        ('wealth', 'an abundance of valuable possessions or money', 'medium'),
        ('poor', 'lacking sufficient money to live at a standard considered comfortable or normal in a society', 'easy'),
        ('rich', 'having a great deal of money or assets; wealthy', 'easy'),
        ('big', 'of considerable size, extent, or intensity', 'easy'),
        ('small', 'of a size that is less than normal or usual', 'easy'),
        ('large', 'of considerable or relatively great size, extent, or capacity', 'easy'),
        ('little', 'small in size, amount, or degree', 'easy'),
        ('tiny', 'very small', 'easy'),
        ('huge', 'extremely large; enormous', 'easy'),
        ('tall', 'of great or more than average height, especially (with reference to an object) relative to width', 'easy'),
        ('short', 'measuring a small distance from end to end', 'easy'),
        ('long', 'measuring a great distance from end to end', 'easy'),
        ('wide', 'of great or more than average width', 'easy'),
        ('narrow', 'of small width in relation to length', 'easy'),
        ('deep', 'extending far down from the top or surface', 'easy'),
        ('high', 'of great vertical extent', 'easy'),
        ('low', 'of less than average height from top to bottom or to the ground from a particular reference point', 'easy'),
        ('full', 'containing or holding as much or as many as possible; having no empty space', 'easy'),
        ('empty', 'containing nothing; not filled or occupied', 'easy'),
        ('heavy', 'of great weight; difficult to lift or move', 'easy'),
        ('light', 'of little weight; easy to lift', 'easy'),
        ('fast', 'moving or capable of moving at high speed', 'easy'),
        ('slow', 'moving or operating, or designed to do so, only at a low speed; not quick or fast', 'easy'),
        ('quick', 'moving fast or doing something in a short time', 'easy'),
        ('early', 'happening or done before the usual or expected time', 'easy'),
        ('late', 'doing something or taking place after the expected, proper, or usual time', 'easy'),
        ('old', 'having lived for a long time; no longer young', 'easy'),
        ('young', 'having lived or existed for only a short time', 'easy'),
        ('new', 'produced, introduced, or discovered recently or now for the first time; not existing before', 'easy'),
        ('good', 'to be desired or approved of', 'easy'),
        ('bad', 'of poor quality or a low standard', 'easy'),
        ('great', 'of an extent, amount, or intensity considerably above the normal or average', 'easy'),
        ('nice', 'giving pleasure or satisfaction; pleasant or attractive', 'easy'),
        ('beautiful', 'pleasing the senses or mind aesthetically', 'medium'),
        ('ugly', 'unpleasant or repulsive, especially in appearance', 'easy'),
        ('clean', 'free from dirt, marks, or stains', 'easy'),
        ('dirty', 'covered or marked with an unclean substance', 'easy'),
        ('dry', 'free from moisture or liquid; not wet or moist', 'easy'),
        ('wet', 'covered or saturated with water or another liquid', 'easy'),
        ('hard', 'solid, firm, and rigid; not easily broken, bent, or pierced', 'easy'),
        ('soft', 'easy to mold, cut, compress, or fold; not hard or firm to the touch', 'easy'),
        ('smooth', 'having an even and regular surface or consistency; free from perceptible projections, lumps, or indentations', 'easy'),
        ('rough', 'having an uneven or irregular surface; not smooth or level', 'easy'),
        ('sharp', '(of an object) having an edge or point that is able to cut or pierce something', 'easy'),
        ('blunt', 'having a dull edge or point; not sharp', 'easy'),
        ('sweet', 'having the pleasant taste characteristic of sugar or honey; not salty, sour, or bitter', 'easy'),
        ('sour', 'having an acid taste like lemon or vinegar', 'easy'),
        ('bitter', 'having a sharp, pungent taste or smell; not sweet', 'easy'),
        ('fresh', 'newly made or obtained; not canned, frozen, or otherwise preserved', 'easy'),
        ('old', 'having lived for a long time; no longer young', 'easy'),
        ('modern', 'relating to the present or recent times as opposed to the remote past', 'medium'),
        ('ancient', 'belonging to the very distant past and no longer in existence', 'medium'),
        ('true', 'in accordance with fact or reality', 'easy'),
        ('false', 'not according with truth or fact; incorrect', 'easy'),
        ('right', 'morally good, justified, or acceptable', 'easy'),
        ('wrong', 'not correct or true', 'easy'),
        ('correct', 'free from error; in accordance with fact or truth', 'easy'),
        ('same', 'identical; not different', 'easy'),
        ('different', 'not the same as another or each other; unlike in nature, form, or quality', 'easy'),
        ('similar', 'having a resemblance in appearance, character, or quantity, without being identical', 'easy'),
        ('equal', 'being the same in quantity, size, degree, or value', 'easy'),
        ('less', 'a smaller amount of', 'easy'),
        ('more', 'a greater or additional amount or degree of', 'easy'),
        ('most', 'greatest in amount or degree', 'easy'),
        ('least', 'smallest in amount, extent, or significance', 'easy'),
        ('much', 'a great amount or quantity of', 'easy'),
        ('many', 'a large number of', 'easy'),
        ('few', 'a small number of', 'easy'),
        ('some', 'an unspecified amount or number of', 'easy'),
        ('any', 'used to refer to one or some of a thing or number of things, no matter how much or how many', 'easy'),
        ('all', 'used to refer to the whole quantity or extent of a particular group or thing', 'easy'),
        ('each', 'used to refer to every one of two or more people or things, regarded and identified separately', 'easy'),
        ('every', 'used to refer to all the individual members of a set without exception', 'easy'),
        ('both', 'used for emphasis to refer to two people or things, regarded and identified together', 'easy'),
        ('either', 'used before the first of two (or occasionally more) alternatives that are being specified', 'easy'),
        ('neither', 'not the one nor the other of two people or things', 'easy'),
        ('yes', 'used to give an affirmative response', 'easy'),
        ('no', 'used to give a negative response', 'easy'),
        ('always', 'at all times; on all occasions', 'easy'),
        ('never', 'at no time in the past or future; not ever', 'easy'),
        ('often', 'many times; frequently', 'easy'),
        ('seldom', 'not often; rarely', 'medium'),
        ('sometimes', 'occasionally, rather than all of the time', 'easy'),
        ('now', 'at the present time or moment', 'easy'),
        ('then', 'at that time; at the time in question', 'easy'),
        ('soon', 'in or after a short time', 'easy'),
        ('later', 'at a time in the near future; afterwards', 'easy'),
        ('once', 'on one occasion or for one time only', 'easy'),
        ('twice', 'two times', 'easy'),
        ('again', 'another time; once more', 'easy'),
        ('still', 'not moving or making a sound', 'easy'),
        ('already', 'before or by now or the time in question', 'easy'),
        ('yet', 'but at the same time; but nevertheless', 'easy'),
        ('just', 'based on or behaving according to what is morally right and fair', 'easy'),
        ('only', 'and no one or nothing more besides; solely or exclusively', 'easy'),
        ('even', 'used to emphasize something surprising or extreme', 'easy'),
        ('also', 'in addition; too', 'easy'),
        ('too', 'to a higher degree than is desirable, permissible, or possible; excessively', 'easy'),
        ('very', 'in a high degree', 'easy'),
        ('quite', 'to the utmost or most absolute extent or degree; absolutely; completely', 'easy'),
        ('almost', 'not quite; very nearly', 'easy'),
        ('nearly', 'very close to; almost', 'easy'),
        ('really', 'in actual fact, as opposed to what is said or imagined to be true or possible', 'easy'),
        ('very', 'in a high degree', 'easy'),
    ]
    
    for word, definition, difficulty in default_words:
        try:
            word_len = len(word)
            cursor.execute('''
                INSERT INTO words (word, definition, difficulty, word_length, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (word, definition, difficulty, word_len, datetime.now().isoformat()))
        except sqlite3.IntegrityError:
            pass
    
    conn.commit()
    conn.close()
    print('数据库初始化完成！已添加默认单词。')

def get_random_words(count=10):
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, word, definition, difficulty, word_length FROM words ORDER BY RANDOM() LIMIT ?', (count,))
    rows = cursor.fetchall()
    conn.close()
    
    words = []
    for row in rows:
        words.append({
            'id': row[0],
            'word': row[1],
            'definition': row[2],
            'difficulty': row[3],
            'word_length': row[4]
        })
    
    return words

def get_words_by_length(min_len, max_len, count=10):
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, word, definition, difficulty, word_length 
        FROM words 
        WHERE word_length >= ? AND word_length <= ?
        ORDER BY RANDOM() LIMIT ?
    ''', (min_len, max_len, count))
    rows = cursor.fetchall()
    conn.close()
    
    words = []
    for row in rows:
        words.append({
            'id': row[0],
            'word': row[1],
            'definition': row[2],
            'difficulty': row[3],
            'word_length': row[4]
        })
    
    return words

def get_word_first_letter(word_id):
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT word FROM words WHERE id = ?', (word_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return row[0][0].upper() if row[0] else None
    return None

def check_word(word_id, answer):
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT word FROM words WHERE id = ?', (word_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return False
    
    correct_word = row[0]
    return correct_word.lower() == answer.lower().strip()

def add_word(word, definition, difficulty='medium'):
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    word_lower = word.lower().strip()
    
    cursor.execute('SELECT id FROM words WHERE LOWER(word) = LOWER(?)', (word,))
    existing = cursor.fetchone()
    
    if existing:
        conn.close()
        return False
    
    try:
        word_len = len(word_lower)
        cursor.execute('''
            INSERT INTO words (word, definition, difficulty, word_length, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (word_lower, definition, difficulty, word_len, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

def get_all_words():
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, word, definition, difficulty, word_length, created_at FROM words ORDER BY word')
    rows = cursor.fetchall()
    conn.close()
    
    words = []
    for row in rows:
        words.append({
            'id': row[0],
            'word': row[1],
            'definition': row[2],
            'difficulty': row[3],
            'word_length': row[4],
            'created_at': row[5]
        })
    
    return words

def add_leaderboard_entry(player_name, duration_seconds, hints_used=0):
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    score = max(0, 10000 - duration_seconds * 10 - hints_used * 100)
    
    cursor.execute('''
        INSERT INTO leaderboard (player_name, duration_seconds, hints_used, score, completed_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (player_name, duration_seconds, hints_used, score, datetime.now().isoformat()))
    
    conn.commit()
    conn.close()
    return True

def get_leaderboard(limit=10):
    conn = Config.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, player_name, duration_seconds, hints_used, score, completed_at
        FROM leaderboard
        ORDER BY score DESC, duration_seconds ASC
        LIMIT ?
    ''', (limit,))
    rows = cursor.fetchall()
    conn.close()
    
    entries = []
    for row in rows:
        entries.append({
            'id': row[0],
            'player_name': row[1],
            'duration_seconds': row[2],
            'hints_used': row[3],
            'score': row[4],
            'completed_at': row[5]
        })
    
    return entries
