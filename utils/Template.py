import jinja2

class Template:

    def __init__(self, all_data, case):
        self.case = case
        self.all_data = all_data

    def template_render(self):
        """
        模板渲染：jinja2.Template(what is {{name}}).render(list)
        动态获取全局变量，并把全局变量替换到对应的用例数据进行请求
        比如，全量变量已有token键值对{'TOKEN':'token-12345677'},且用例文件中请求头headers字段存在
        {"Authorization": "{{TOKEN}}"}的键值对，则该方法可以直接匹配并替换
        """
        case = eval(jinja2.Template(str(self.case)).render(self.all_data))
        return case