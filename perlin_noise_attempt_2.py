import pygame,sys,random,math
from pygame.locals import QUIT

screen_x=640
screen_y=640

pygame.init()
screen=pygame.display.set_mode((screen_x,screen_y))
pygame.display.set_caption('')

class vector:
    def __init__(self,magnitude,rotation):
        self.magnitude=magnitude
        self.rotation=rotation
        self.true_rotation=math.radians(rotation)
        self.x_mag=self.magnitude*math.sin(self.true_rotation)
        self.y_mag=self.magnitude*math.cos(self.true_rotation)

    def __repr__(self):
        return str([self.magnitude,math.degrees(self.true_rotation),self.x_mag,self.y_mag])

    def update(self):
        self.x_mag=self.magnitude*math.sin(self.true_rotation)
        self.y_mag=self.magnitude*math.cos(self.true_rotation)
        self.true_rotation=math.radians(self.rotation)

def sign(x):
    if x>=0:
        return 1
    else:
        return -1

def smootherstep(x):
    x=min(max(x,-1),1)
    return min(max(((abs(x)**3)*(abs(x)*((abs(x)*6)-15)+10)),0),1)*sign(x) #clamps between -1 and 1

def dot_prod(vec1,vec2):
    return (vec1.x_mag*vec2.x_mag)+(vec1.y_mag*vec2.y_mag)

point_vectors=[]
for e in range(0,256+1):
    temp_point_vectors_row=[]
    for f in range(0,256+1):
        temp_point_vectors_row.append(vector(1,360*random.random()))
    point_vectors.append(temp_point_vectors_row)

def point_to_vec(origin_pos,destination_pos): #sets of co-ordinates
    magnitude=math.dist(origin_pos,destination_pos)
    dist_x=destination_pos[0]-origin_pos[0]
    dist_y=destination_pos[1]-origin_pos[1]
    rotation=math.degrees(math.atan2(dist_y,dist_x))
    if rotation<0:
        rotation+=360
    return vector(magnitude,rotation)



def height(x,y): #unit grid so just divide rect values by magicky number ig
    inner_square=(math.floor(x),math.floor(y)) 
    corner_vectors=[point_vectors[inner_square[0]][inner_square[1]], #all 4 corners
                    point_vectors[inner_square[0]][inner_square[1]+1],
                    point_vectors[inner_square[0]+1][inner_square[1]],
                    point_vectors[inner_square[0]+1][inner_square[1]+1]]
    
    raw_corner_scalars=[dot_prod(corner_vectors[0],point_to_vec((x,y),(inner_square[0],inner_square[1]))), #raw dot product
                        dot_prod(corner_vectors[1],point_to_vec((x,y),(inner_square[0],inner_square[1]+1))),
                        dot_prod(corner_vectors[2],point_to_vec((x,y),(inner_square[0]+1,inner_square[1]))),
                        dot_prod(corner_vectors[3],point_to_vec((x,y),(inner_square[0]+1,inner_square[1]+1)))]
    
    x_interpolation=raw_corner_scalars[0]+(smootherstep(x-math.floor(x))*(raw_corner_scalars[2]-raw_corner_scalars[0])) #this comes from the department of compsci at cambridge god knows how they made such a simple algo look so weird
    y_interpolation=raw_corner_scalars[1]+(smootherstep(x-math.floor(x))*(raw_corner_scalars[3]-raw_corner_scalars[1]))
    return x_interpolation+(smootherstep(y-math.floor(y))*(y_interpolation-x_interpolation)) #edit this at your peril...

tick=0
while True:
    clock=pygame.time.Clock()
    tick+=1
    screen.fill((0,0,0))

    for e in range(0,64):
        for f in range(0,64):
            height_col_val=height(e/8,f/8)
            height_col_tuple=(255*abs(height_col_val),255*abs(height_col_val),255*abs(height_col_val)) #redundant but lets me add special cases
            pygame.draw.rect(screen,(height_col_tuple),pygame.Rect(e*10,f*10,10,10))

    for e in range(0,len(point_vectors)):
        for f in range(0,len(point_vectors[e])):
            point_vectors[e][f].rotation+=4
            point_vectors[e][f].update()

    clock.tick(60)
    for event in pygame.event.get():
       if event.type == QUIT:
           pygame.quit()
           sys.exit()
    pygame.display.update()