from typeguard import typechecked
import base64
from PIL import Image, ImageOps
from pathlib import Path
from io import BytesIO
from classes.Box import Box
from classes.ImageClass import ImageClass
from nicegui import ui 

@typechecked
class DatasetImage:
    imgBytes:bytes
    name: str
    mime:str
    boxes: list[Box]
    imageClasses: list[ImageClass]
    status:SyntaxWarning
    refreshBadge=None
    button: ui.button
    buttonLabel: ui.label

    def __init__(self, img:bytes| Path, name:str, mime:str | None=None):
        if isinstance(img, bytes):
            self.imgBytes=img
        else:
            self.imgBytes=img.read_bytes()
        self.name=name
        if mime is None:
            self.mime=self.getMimeType()
        else:
            self.mime=mime
        self.boxes=[]
        self.imageClasses=[]
        self.status='Todo'
        self.refreshBadge=None
        self.button=None
        self.buttonLabel=None

    def getUrl(self) -> str:
        return f'data:{self.mime};base64,{base64.b64encode(self.imgBytes).decode()}'
    
    def getPIL(self)-> Image:
        return Image.open(BytesIO(self.imgBytes))
    
    def getThumbnail(self, size: tuple[int, int] = (256, 160)) -> Image.Image:
        with Image.open(BytesIO(self.imgBytes)) as img:
            img.thumbnail(size)
            return img.copy()

    def getMimeType(self) -> str:
        with Image.open(BytesIO(self.imgBytes)) as img:
            return Image.MIME[img.format]

    def getImageSize(self) -> tuple[int, int]:
        with Image.open(BytesIO(self.imgBytes)) as img:
                    return img.width, img.height

    def appendBox(self,box:Box):
         self.boxes.append(box)

    def appendMultipleBoxes(self, boxesList: list[Box]):
         for box in boxesList:
              self.appendBox(box)

    def appendClass(self, imageClass: ImageClass):
         self.imageClasses.append(imageClass)
    def removeClass(self, imageClass: ImageClass):
         self.imageClasses.remove(imageClass)

    def getBoxesDataForYOLO(self) ->list[str]:
        wImg, hImg = self.getImageSize()
        lines=[]
        for box in self.boxes:
            classId, cX, cY, w, h=box.getBoxDataForYOLO()
            lt=[(cX-w/2)/wImg, (cY-h/2)/hImg]
            pb=[(cX+w/2)/wImg, (cY+h/2)/hImg]
            if lt[0]<0: lt[0]=0
            if lt[1]<0: lt[1]=0
            if pb[0]>1: pb[0]=1
            if pb[1]>1: pb[1]=1 

            nW=pb[0]-lt[0]
            nH=pb[1]-lt[1]
                 

            lines.append(f'{str(classId)} {str(lt[0]+nW/2)} {str(lt[1]+nH/2)} {str(nW)} {str(nH)}')
        return lines

    def getImageRecognitionDataForJSON(self)->dict:
        annotations=[] 
        for i in range(len(self.imageClasses)):
              annotations.append(self.imageClasses[i].className)
        return {
             "image": self.name,
             "annotations": annotations
                }
    # def getImageRecognitionDataForCSV(self)->list[str, str]:
    #      classes=[cls.className for cls in self.imageClasses]
    #      return [self.name, '"['+','.join(classes)+']"']

    def getImageRecognitionDataForCSV(self, classesList: list[ImageClass])->list:
         row=[self.name]
         for cls in classesList:
            isAssigned=False
            for imgCls in self.imageClasses:
                   if imgCls.innerId==cls.innerId:
                        isAssigned=True
                        break
            if isAssigned:
                 row.append(1)
            else:
                 row.append(0)
            
         return row
    
    def updateStatus(self,newStatus:str):
         if newStatus=='Todo' or newStatus=='Done' or newStatus=='Review':
              self.status=newStatus
              self.refreshBadge()
    def getBoxesListCopy(self) -> list[Box]:
         return [box.getBoxCopy() for box in self.boxes]

    