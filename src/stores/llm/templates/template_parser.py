import os
 #كلاس تمبليت بارسل
class TemplateParser:
    #دالة الانيت بتاخد اللغة و اللغة الافتراضية
    # وبيتعرفوا فيها بالاضافة الى الباث الحالي مع فانكشن اعداد اللغة


    def __init__(self,language:str = None , default_language = 'en'):
        self.current_path = os.path.dirname(os.path.abspath(__file__))
        self.language = None
        self.default_language = default_language
        self.set_language(language)

    #دالة اعداد اللغة بتاخد اللغة لو اللغة مش موجودة بتخلي اللغة هي اللغة الافتراضية
    #بتعرف مسار ملف اللغة
    #لو موجود اللغة بتكون اسم الملف لو لا اللغة بتكون الافتراضية

    def set_language(self, language: str):
        if not language:
            self.language = self.default_language

        language_path = os.path.join(self.current_path,"locales", self.language) #المفروض تمرر self.language لانها ب none
        
        if os.path.exists(language_path): #لو روحت على اسم اللغة اللي مديهولي ولقيته
            self.language = language
        else:
            self.language = self.default_language
            
    """
    #دالة الجيت بتاخد الجروب أي : ملف الراج بداخل اللغة
    #وبتاخد المفتاح اي: اسم متغير البرومبت داخل الراج
    #وبتاخد دكشناري فارز فيه المتغيرات اللي المفروض المفتاح ياخدها 
    """
    #لو الجروب او المفتاح مش موجودين هترجع نون
    #  - هتعرف مسار الجروب
    # - هتعرف اللفة المخارة بتساوي اللغة الحالية
    #لو مسار الجروب مش موجود دة معناه ان اللغة مش مختارة فهنخلي المسار يروح للغة الافتراضية
    #  واللغة التراجيتيد بتساوي اللغة الافتراضية 
    # - لو مسار الجروب الجديد مش موجود هترجع نون
    #  - هنعمل موديول دة جواه ايمبورت مسار الجروب بتاع اللغة المختارة
    #  - لو مش موجود هنرجع نون
    #  - هنعرف كي اتربيوت ودة بنعرف جواه متغير البرومبت اللي احنا عايزينه 
    # - هنعمل ريترن للكي اتربيوت دوت الدالة اللي هنديها الفارز تعوضهم في البرومبت
    def get(self, group:str, key:str, vars:dict = {}): #بيقول مينفعش تبعت قوس فاضي

        if not group or not key:
            return None
        
        targeted_language = self.language
        group_path = os.path.join(self.current_path,"locales",self.language,f"{group}.py") 

        if not os.path.exists(group_path): #لو الجروب باث مش موجود دة معناه عدم وجود فولدر اللغة اللي هو اختارها
            group_path = os.path.join(self.current_path,"locales",self.default_language,f"{group}.py")
            targeted_language = self.default_language
        if not os.path.exists(group_path):
            return None
        
        # import group module
        module = __import__(f"stores.llm.templates.locales.{targeted_language}.{group}", fromlist=[group])
        key_attribute = getattr(module, key) #مسكنا فايربل البرومبت

        return key_attribute.substitute(vars)


