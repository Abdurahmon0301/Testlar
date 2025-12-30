from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework import permissions, generics, status, mixins
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from django.utils import timezone
from .serializers import ExamCreateSerializer, KursSerializer, GuruhSerializer, ExamDetailSerializers, ResultSerializer
from .serializers import SavolSerializer
from common.models import Kurs,Guruh, Exam, Savol
from common.utils import send_telegram_message


class KursList(generics.ListCreateAPIView):
    queryset = Kurs.objects.all()
    serializer_class = KursSerializer
    permission_classes = [permissions.AllowAny]
    
    def list(self, request):
        queryset = self.get_queryset()
        serializer = KursSerializer(queryset, many=True)
        return Response(serializer.data)
    
class SavolList(generics.ListAPIView):
    queryset = Savol.objects.all()
    serializer_class = SavolSerializer
    permission_classes = [permissions.AllowAny]
    
    def list(self, request):
        queryset = self.get_queryset()
        serializer = SavolSerializer(queryset, many=True)
        return Response(serializer.data)



class SavolCreate(APIView):
    permission_classes = [permissions.AllowAny]
    @swagger_auto_schema(request_body=SavolSerializer)
    

    def post(self, request):
        try:
            serializer = SavolSerializer(data=request.data)

            if serializer.is_valid():
                serializer.save()
                return Response(
                    {"message": f"Savol yaratildi: {serializer.data}"},
                    status=status.HTTP_201_CREATED
                )
        except Exception as e:
            print(f"Xatolik yuz berdi {e}")

class GuruhList(generics.ListCreateAPIView):
    queryset = Guruh.objects.all()
    serializer_class = GuruhSerializer
    permission_classes = [permissions.AllowAny]


class ExamCreateView(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=ExamCreateSerializer)
    
    def post(self, request):
        exam = ExamCreateSerializer(data=request.data)

        if exam.is_valid():
            exam.save()
            return Response(
                {"message": f"yaratildi {exam.data}"},
                status=status.HTTP_201_CREATED
            )

        return Response(
            exam.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
        
class ExamView(APIView):
    permission_classes = [permissions.AllowAny]
    savollar = SavolSerializer
    
    def get(self, request, code):




        
        try:
            exam = Exam.objects.get(code = code)
            savol_obj = Savol.objects.filter(kurs=exam.kurs)
            if exam.expired_at <= timezone.now():
                return Response(f"{code} - ushbu imtihon vaqti o'tgan", status=404)
            else:
                savollar = []
                savollar.append({"exam_id": exam.guruh.id})
                for i in savol_obj:
                    savol = {}
                    savol["matn"] = i.matn
                    savol["id"] = i.id
                    savol["a"] = i.variant_a
                    savol["b"] = i.variant_b
                    savol["c"] = i.variant_c
                    savol["d"] = i.variant_d  
                    savol["isTrue"] = True
                    # savol["javob"] = i.javob
                    savollar.append(savol)

                if savollar:
                    return Response(
                        data={"savollar": savollar},
                        status=200
                    )

                return Response(
                    "Savollar yo'q",
                    status=404
                )
        except Exam.DoesNotExist:
            
            print(code)
            return Response(f"{code} - ushbu imtihon topilmadi", status=404)
        
 
class ResultView(APIView):
    permission_classes = [permissions.AllowAny]
    @swagger_auto_schema(request_body=ResultSerializer)

    

    def post(self,request):
        data = request.data
        javoblar = []


        for key in data:

            savol = Savol.objects.get(id=key["question_id"])
            if savol.javob == key["user_answer"]:
                javoblar.append(
                    {
                        "savol": savol.matn,
                        "true_answer": savol.javob,
                        "user_answer": True
                    }
                )
            else:
                javoblar.append(
                    {
                        "savol": savol.matn,
                        "true_answer": savol.javob,
                        "user_answer": False
                    }
                )

        send_telegram_message(chat_id="-1003073215342", message=javoblar)

        return Response(
            data = javoblar
        )