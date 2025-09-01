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
    y_interpolation=raw_corner_scalars[1]+(smootherstep(x-math.floor(x))*(raw_corner_scalars[3]-raw_corner_scalars[1])) #if you have a problem take it up with the 2017-18 cambridge further graphics syllabus appendix B
    return x_interpolation+(smootherstep(y-math.floor(y))*(y_interpolation-x_interpolation)) #edit this at your peril...

tick=0

def clamp(x,min_val,max_val):
    return min(max(x,min_val),max_val)

def col_sanitise(colour):
    return (clamp(colour[0],0,255),clamp(colour[1],0,255),clamp(colour[2],0,255))

def height_classification(height):
    col=(0,0,0)
    if height<=-0.25:
        col=(0,0,max(255*((1.1*height)+1),10))
    elif height>-0.25 and height<=-0.05:
        col=(232*(1+height/2), 198*(1+height/2), 26*(height+1))
    elif height>-0.05 and height<=0.3:
        col=(80*(height+1),204*(1.1-height),36*(height+1))
    elif height>0.3 and height<=0.5:
        col=(136*(height+0.5),140*(height+0.5),141*(height+0.5))
    elif height>0.5:
        col=(128*min(1.3+height*1.4,2),128*min(1.3+height*1.4,2),128*min(1.3+height*1.4,2))
    else:
        col=(255,255,255) #shouldnt get used - safety feature
    return col_sanitise(col)



rect_size_index=5
rect_sizes=[1,2,4,5,8,10,16,20,32,40,64,80,128,160,320,640] #(factors of 640, if they weren't factors there would be a black line in the bottom right)
rect_size=rect_sizes[rect_size_index]

while True:
    clock=pygame.time.Clock()
    tick+=1
    screen.fill((0,0,0))
    this_frame_click=pygame.mouse.get_pressed()
    frame_click=[this_frame_click[0] and not prev_frame_click[0],this_frame_click[1] and not prev_frame_click[1],this_frame_click[2] and not prev_frame_click[2]]
    if frame_click[0]:
        rect_size_index-=1
    elif frame_click[2]:
        rect_size_index+=1

    rect_size_index=clamp(rect_size_index,0,len(rect_sizes)-1)
    rect_size=rect_sizes[rect_size_index]

    for e in range(0,640//rect_size):
        for f in range(0,640//rect_size):
            height_col_val=height(e/8,f/8)#+(height(e/2,f/2)/8)
            height_col_tuple=height_classification(height_col_val)
            #height_col_tuple=(255*abs(height_col_val),255*abs(height_col_val),255*abs(height_col_val)) #redundant but lets me add special cases
            pygame.draw.rect(screen,height_col_tuple,pygame.Rect(e*rect_size,f*rect_size,rect_size,rect_size))

    for e in range(0,len(point_vectors)):
        for f in range(0,len(point_vectors[e])):
            point_vectors[e][f].rotation+=4
            point_vectors[e][f].update()

    prev_frame_click=pygame.mouse.get_pressed()
    clock.tick(60)
    for event in pygame.event.get():
       if event.type == QUIT:
           pygame.quit()
           sys.exit()
    pygame.display.update()