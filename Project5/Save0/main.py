# while True:
#     if can_harvest():
#         harvest()
#     else:
#         move(North)
#         harvest()

#--------------------------------------

# while True:
#     if can_harvest():
#         harvest()
#         plant(Entities.Bush)
#         move(North)
#     else:
#         plant(Entities.Bush)
#         move(North)

#--------------------------------------

#from cmath import sqrt

# while True:
#     for i in range(get_world_size()):
#         if can_harvest():
#             harvest()
#             plant(Entities.Grass)
#             move(North)
#         else:
#             plant(Entities.Grass)
#             move(North)
#     move(East)

#---------------------------------------

# while True:
#     for i in range(get_world_size()):
#         if can_harvest():
#             harvest()
#             if get_ground_type() == Grounds.Grassland:
#                 till()
#             plant(Entities.Carrot)
#             move(North)
#         else:
#             plant(Entities.Carrot)
#             move(North)
#     move(East)

#---------------------------------------

# while True:
#     for i in range(get_world_size()):
#         if can_harvest():
#             harvest()
#             if get_ground_type() == GroundType.Soil:
#                 till()
#             plant(Entities.Carrot)
#             move(North)
#         else:
#             plant(Entities.Carrot)
#             move(North)
#     move(East)


# while True:
#     for i in range(get_world_size()):
#         if can_harvest():
#             harvest()

#             if get_ground_type() == GroundType.Soil:
#                 till()

#             print(get_water())
#             if (get_water() < 0.5):
#                 use_item(Items.Water)

#             plant(Entities.Carrot)
#             move(North)

#         else:
#             plant(Entities.Carrot)
#             move(North)

#     move(East)



#----------------------------------------
   
# if (get_pos_x() == 0 and get_pos_y() == 0):
#     move(North)
# else:
#     clear()

# while True:
#     x = get_pos_x()
#     y = get_pos_y()
   
#     #KONUMUNU HASAT ET
#     if can_harvest():
#         harvest()
		
#         if get_ground_type() == Grounds.Soil:
#             plant(Entities.Carrot)
		
#         else:
#             till()
#             plant(Entities.Carrot)
	
#     #SUYUNA BAK
#     water = get_water()
#     if (water < 0.3) and (num_items(Items.Water) > 30):
#         #print(water)
#         use_item(Items.Water)


#     #HAREKET ET
#     if y == get_world_size() - 1:
#         #print(get_world_size())
#         move(East)
#         move(North)
#     else:
#         move(North)


# --------------------



# def move_tiles(n, dir):
#     for i in range(n):
#         move(dir)

# def next_line():
#     move_tiles(1, East)
#     move_tiles(1, North)

# def return_to_start():
#     x = get_pos_x()
#     y = get_pos_y()

#     if y == get_world_size() - 1 and x == get_world_size() - 1:
#         move_tiles(x, West)
#         move_tiles(y, South)

# def water_tile():
#     if get_water() < 0.3 and num_items(Items.Water) > 100:
#         use_item(Items.Water)

# def plant_tile():
#     water_tile()
#     while get_entity_type() == None:
#         if num_items(Items.Wood) > 500 and num_items(Items.Hay) > 500:
#             if get_ground_type() == Grounds.Grassland:
#                 till()
#             plant(Entities.Carrot)

#         elif num_items(Items.Wood) < 200 and num_items(Items.Hay) > 500:
#             if get_ground_type() == Grounds.Soil:
#                 till()
#             plant(Entities.Bush)
				
#         elif num_items(Items.Wood) > 500 and num_items(Items.Hay) < 200:
#             if get_ground_type() == Grounds.Soil:
#                 till()  
#             plant(Entities.Grass)


# def harvest_tile():
#     if can_harvest():
#         harvest()
#         plant_tile()
#     else:
#         plant_tile()

# def scan():
#     x = get_pos_x()
#     y = get_pos_y()
#     return_to_start()
	
#     for i in range(get_world_size()-1):
#         harvest_tile()
#         move_tiles(1, North)
#     next_line()

# clear()
# scan()

#---------------------------------------------------------------

def move_tiles(n, dir):
	for i in range(n):
		move(dir)

def return_to_start():
	x = get_pos_x()
	y = get_pos_y()

	move_tiles(x, West)
	move_tiles(y, South)

def water_tile(percentage):
	if get_water() < percentage and num_items(Items.Water) > 100:
		use_item(Items.Water)
		#print("sulama")

#Bundaki koordinatlari get_position gibi bir fonk ile atamak istiyorum.
def plant_optimized_entity(entity, water_percentage):

	if entity == Entities.Tree:
		x = get_pos_x()
		y = get_pos_y()
		if (x%2 == 0 and y%2 == 0) or (x%2 != 0 and y%2 != 0):		
			plant_entity(Entities.Tree)
			water_tile(water_percentage)
		else:
			plant_entity(Entities.Bush)

	#BALKABAGI optimize edilmesi gerekli	
	if entity == Entities.Pumpkin:
		prepare_ground_for(Entities.Pumpkin)
		plant(Entities.Pumpkin)

	if entity == Entities.Carrot:
		prepare_ground_for(Entities.Carrot)
		plant(Entities.Carrot)
	
	if entity == Entities.Bush:
		prepare_ground_for(Entities.Bush)
		plant(Entities.Bush)	

	if entity == Entities.Grass:
		prepare_ground_for(Entities.Grass)
		plant(Entities.Grass)	

def prepare_ground_for(entity):
	ground = get_ground_type()

	if entity == Entities.Carrot:
		if ground == Grounds.Grassland:
			till()

	elif entity == Entities.Bush:
		if ground == Grounds.Soil:
			till()

	elif entity == Entities.Grass:
		if ground == Grounds.Soil:
			till()

	elif entity == Entities.Pumpkin:
		if ground == Grounds.Grassland:
			till()	

def plant_entity(entity):

	if entity == Entities.Carrot:
		prepare_ground_for(Entities.Carrot)
		plant(Entities.Carrot)
	
	elif entity == Entities.Bush:
		prepare_ground_for(Entities.Bush)
		plant(Entities.Bush)	

	elif entity == Entities.Grass:
		prepare_ground_for(Entities.Grass)
		plant(Entities.Grass)

	elif entity == Entities.Pumpkin:
		prepare_ground_for(Entities.Pumpkin)
		plant(Entities.Pumpkin)
	
	elif entity == Entities.Tree:
		prepare_ground_for(Entities.Tree)
		plant(Entities.Tree)
		water_tile(0.5)	

def harvest_tile_optimized(entity, water_percentage):
	if can_harvest():
		harvest()
		#print(get_entity_type())	
	plant_optimized_entity(entity, water_percentage)
	#print(get_entity_type())


def scan():

	Entity = Entities.Pumpkin
	Water_percentage = 0.2

	return_to_start()
	
	size = get_world_size()
	direction = North

	for x in range(size):

		for y in range(size):
			harvest_tile_optimized(Entity, Water_percentage)

			if y < size - 1:
				move(direction)

		if x < size - 1:
			move(East)

			if direction == North:
				direction = South
			else:
				direction = North


#clear()

while True:
	scan()

#---------------------------------------------------------------


#HYPER tree


	
