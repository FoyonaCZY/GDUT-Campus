"""Generate geometry-only lettering using the same font as campus signs."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from inscriptions import letters

WORDS=['早安','校园','早餐','热饮','咖啡','点餐','取餐','请勿倚靠','营业时间','欢迎光临','到店取餐',
       '现磨咖啡','冰饮','美味时刻','早餐供应','轻食','CLASSIC','COFFEE','GOOD MORNING',
       '01','02','03','04','05','06','07','08','09','10','自助点餐','请在此排队','服务台',
       '第一饭堂','二楼餐厅','学生食堂','开放时间','一楼','二楼','广工','大学城校区',
       '图书馆','广东工业大学','入馆须知','自助还书','图书归还','新书推荐','馆藏检索','中庭',
       'LIBRARY','INFORMATION','RETURN','NEW BOOKS','自习区','借阅区','广工文库','阅览室','教学三号楼',
       '教学楼','实验室','上课中','楼层索引','公共空间','自行车停放处','非机动车停放区','请放入图书','扫描条码','还书','检索','按书名查询','请取走凭条','确认','返回',
       '请输入书名','智能还书','操作指引','查询','下一步','检索系统','书目检索','请放置图书','开放服务',
       '早餐  午餐  晚餐','餐厅','借阅咨询','图书捐赠','借还书','咨询服务','服务指南','读者证','图书推荐','高校图书馆','请轻放']
if __name__=='__main__':
    dest=Path(__file__).with_name('words.mjs')
    dest.write_text('// Generated with signs.py.\nexport default '+json.dumps({w:letters(w)for w in WORDS},
        separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
