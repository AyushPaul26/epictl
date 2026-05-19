import os
CONFIG_FILE_PATH = os.path.expanduser("~/.epictl.json")
CONFIG_FILE_DEFAULT = {
    "active_config": None,
    "configs": []
}

BOM_PAYLOAD = {
   "source": "BO",
    "group": "",
    "whereClause": "",
    "pageSize": 100,
    "absolutePage": 1
}

BOM_CONTEXT_HEADER = {"Context":{
      "BpmData":[
         {
            "Password":"",
            "ButtonValue":0,
            "Character01":"",
            "Character02":"",
            "Character03":"",
            "Character04":"",
            "Character05":"",
            "Character06":"",
            "Character07":"",
            "Character08":"",
            "Character09":"",
            "Character10":"",
            "Character11":"",
            "Character12":"",
            "Character13":"",
            "Character14":"",
            "Character15":"",
            "Character16":"",
            "Character17":"",
            "Character18":"",
            "Character19":"",
            "Character20":"",
            "Number01":0,
            "Number02":0,
            "Number03":0,
            "Number04":0,
            "Number05":0,
            "Number06":0,
            "Number07":0,
            "Number08":0,
            "Number09":0,
            "Number10":0,
            "Number11":0,
            "Number12":0,
            "Number13":0,
            "Number14":0,
            "Number15":0,
            "Number16":0,
            "Number17":0,
            "Number18":0,
            "Number19":0,
            "Number20":0,
            "Date01":None,
            "Date02":None,
            "Date03":None,
            "Date04":None,
            "Date05":None,
            "Date06":None,
            "Date07":None,
            "Date08":None,
            "Date09":None,
            "Date10":None,
            "Checkbox01":False,
            "Checkbox02":False,
            "Checkbox03":False,
            "Checkbox04":False,
            "Checkbox05":False,
            "Checkbox06":False,
            "Checkbox07":False,
            "Checkbox08":False,
            "Checkbox09":False,
            "Checkbox10":False,
            "ShortChar01":"",
            "ShortChar02":"",
            "ShortChar03":"",
            "ShortChar04":"",
            "ShortChar05":"",
            "ShortChar06":"",
            "ShortChar07":"",
            "ShortChar08":"",
            "ShortChar09":"",
            "ShortChar10":"",
            "SysRowID":"4d905689-8e7f-48bd-a1de-33d7ddf662c3",
            "RowMod":"",
            "SpecifiedProperties":"AAAAAAAAAAAAAQ==",
            "UserDefinedColumns":{
               
            }
         }
      ],
      "Client":[
         {
            "ClientType":"Kinetic",
            "ProcessId":"ErpBpmStudioHome",
            "AssemblyName":"Erp.ErpBpmStudioHome",
            "CurrentUserId":"epicoredge",
            "CurrentCompany":"165371",
            "CurrentPlant":"MfgSys",
            "CGCCode":""
         }
      ]
   }
}
