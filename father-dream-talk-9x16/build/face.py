import cv2,json,subprocess,numpy as np,mediapipe as mp,sys
out={}
fd=mp.solutions.face_detection.FaceDetection(model_selection=1,min_detection_confidence=.4)
for n in('main','end'):
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',f'{n}.mp4','-vf','fps=2','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    r=[];i=0
    while True:
        b=p.stdout.read(480*864*3)
        if len(b)<480*864*3: break
        f=np.frombuffer(b,np.uint8).reshape(864,480,3); d=fd.process(np.ascontiguousarray(f)).detections
        if d:
            q=max(d,key=lambda z:z.location_data.relative_bounding_box.height).location_data.relative_bounding_box
            r.append([i/2,(q.xmin+q.width/2)*480,(q.ymin+q.height/2)*864,q.height*864])
        else: r.append([i/2,None,None,None])
        i+=1
    out[n]=r; a=np.array([z[1:] for z in r if z[1]]); print(n,len(r),'found',len(a),'cx',np.percentile(a[:,0],[2,50,98]).round(),'cy',np.percentile(a[:,1],[2,50,98]).round(),'h',np.percentile(a[:,2],[2,50,98]).round())
json.dump(out,open('face.json','w'))
