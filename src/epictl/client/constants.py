import os
CONFIG_FILE_PATH = os.path.expanduser("~/.epictl.json")
CONFIG_FILE_DEFAULT = {
    "active_config": None,
    "configs": []
}

HOME_DIR = os.path.expanduser("~")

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


BPM_DIRECTIVE_KEYS = [
    "DirectiveID",
    "Source",
    "BpMethodCode",
    "DirectiveType",
    "Name",
    "Order",
    "IsEnabled",
    "ReenterMax",
    "PreventDeadloops",
    "VisibilityScope",
    "Company",
    "DirectiveGroup",
    "IsUpToDate",
    "CGCCode",
    "Body",
    "Thumbnail",
    "SysRevID",
    "SysRowID",
    "Description",
    "IsProtected",
    "DisplayOrder",
    "CompilerDiagnostics",
    "BitFlag",
    "RowMod",
]

INITIAL_BPM_UPDATE_CONFIG = {
    "BitFlag": 0,
    "Body": None,
    "BpMethodCode": "Erp.BO.SalesOrder.MasterUpdate",
    "CGCCode": None,
    "Company": "165371",
    "CompilerDiagnostics": "",
    "Description": "PLACEHOLDER",
    "DirectiveGroup": "WBC",
    "DirectiveID": "2ed382de-4264-40e0-a0fb-9907ba7d31dc",
    "DirectiveType": 1,
    "DisplayOrder": 0,
    "IsEnabled": False,
    "IsProtected": False,
    "IsUpToDate": True,
    "Name": "PLACEHOLDER", # update with manifest 
    "Order": 70,
    "PreventDeadloops": False,
    "ReenterMax": 1000,
    "RowMod": "A",
    "Source": "BO",
    "SysRevID": 0,
    "SysRowID": "00000000-0000-0000-0000-000000000000",
    "Thumbnail": None,
    "VisibilityScope": 0,
}


MANIFEST_FILE = {
    "version": "1.0.0",
    "bpmConfig": {
        "Source": "BO",
        "BpMethodCode": "Erp.BO.SalesOrder.MasterUpdate",
        "Name": "WBC_CalcTotalCubeAndWeight",
        "Order": 30,
        "IsEnabled": False,
        "ReenterMax": 1000,
        "PreventDeadloops": False,
        "VisibilityScope": 0,
        "Company": "165371",
        "DirectiveGroup": "WBC",
        "IsUpToDate": True,
        "CGCCode": None,
        "Description": None,
        "IsProtected": False,
        "DisplayOrder": 30,
        "CompilerDiagnostics": "",
        "BitFlag": 0, 
    }
}

NOT_IN_MANIFEST = ["DirectiveID", "DirectiveType", "Body", "Thumbnail", "SysRevID", "SysRowID"]

BODY_TEMPLATE = {
    "Body": (
        '<?xml version="1.0" encoding="utf-16"?>'
        '<DirectiveDefinition2 AdditionalUsings="" Version="3" '
        'xmlns="clr-namespace:Ice.Lib.Bpm.Model;assembly=Ice.Lib.Bpm.Shared" '
        'xmlns:icbb="clr-namespace:Ice.Contracts.BO.BpMethod;assembly=Ice.Contracts.BO.BpMethod" '
        'xmlns:ilbma="clr-namespace:Ice.Lib.Bpm.Model.Actions;assembly=Ice.Lib.Bpm.Shared" '
        'xmlns:scg="clr-namespace:System.Collections.Generic;assembly=System.Private.CoreLib" '
        'xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml">'
        '<DirectiveDefinition2.AdditionalReferences>'
        '<scg:List x:TypeArguments="icbb:ReferencesGroup" Capacity="0" />'
        '</DirectiveDefinition2.AdditionalReferences>'
        '<DirectiveDefinition2.Nodes>'
        '<x:Reference>__ReferenceID0</x:Reference>'
        '</DirectiveDefinition2.Nodes>'
        '<DirectiveDefinition2.StartNode>'
        '<DirectiveStep Next="{x:Null}" x:Name="__ReferenceID0" '
        'DisplayName="Execute Custom Code 0" Id="323521b0-cd6e-4b61-b617-d5e3e17dbe6b">'
        '<DirectiveStep.Action>'
        '<ilbma:CustomCodeAction Code="" ExecutionRule="OnceForAllMatching" Id="0" '
        'IsAsync="False" PrimaryTable="ds.OrderHed" RecordMode="Nothing" '
        'TerminateOnError="False" ValidationState="NotConfigured" />'
        '</DirectiveStep.Action>'
        '<DirectiveStep.VisualProperties>'
        '<VisualPropertiesStorage>'
        '<x:Int64 x:Key="ElementX">195</x:Int64>'
        '<x:Int64 x:Key="ElementY">95</x:Int64>'
        '<LinkProperties x:Key="ExitLink" DestinationConnectorId="-1" SourceConnectorId="-1" />'
        '</VisualPropertiesStorage>'
        '</DirectiveStep.VisualProperties>'
        '</DirectiveStep>'
        '</DirectiveDefinition2.StartNode>'
        '<DirectiveDefinition2.Variables>'
        '<scg:List x:TypeArguments="DirectiveVariable2" Capacity="0" />'
        '</DirectiveDefinition2.Variables>'
        '<DirectiveDefinition2.VisualProperties>'
        '<VisualPropertiesStorage>'
        '<x:Int64 x:Key="ElementX">10</x:Int64>'
        '<x:Int64 x:Key="ElementY">10</x:Int64>'
        '<x:Int64 x:Key="Ice.UI.Bpm.Widgets.CustomCodeActionPluginInstanceCounter">1</x:Int64>'
        '<LinkProperties x:Key="ExitLink" DestinationConnectorId="7" SourceConnectorId="10">'
        '<LinkProperties.Points>'
        '<Point>125,55</Point><Point>145,55</Point><Point>180,55</Point>'
        '<Point>180,140</Point><Point>200,140</Point>'
        '</LinkProperties.Points>'
        '</LinkProperties>'
        '</VisualPropertiesStorage>'
        '</DirectiveDefinition2.VisualProperties>'
        '</DirectiveDefinition2>'
    ),
}

# example_body_code_update{
#  {
#     "Version": 3,
#     "Nodes": [
#         {
#             "$type": "Ice.Lib.Bpm.Model.DirectiveStep, Ice.Lib.Bpm.Shared",
#             "VisualProperties": {
#                 "$type": "Ice.Lib.Bpm.Model.VisualPropertiesStorage, Ice.Lib.Bpm.Shared",
#                 "ElementX": 280,
#                 "ElementY": 85,
#                 "ExitLink": {
#                     "$type": "Ice.Lib.Bpm.Model.LinkProperties, Ice.Lib.Bpm.Shared",
#                 },
#             },
#             "Id": "70f7831f-8557-444d-998f-dc6aca8d7074",
#             "DisplayName": "Execute Custom Code 5",
#             "Action": {
#                 "$type": "Ice.Lib.Bpm.Model.Actions.CustomCodeAction, Ice.Lib.Bpm.Shared",
#                 "ValidationState": 0,
#                 "ExecutionRule": 2,
#                 "PrimaryTable": "ds.OrderHed",
#                 "Code": "",
#                 "IsAsync": False,
#                 "RecordMode": 0,
#             },
#         },
#     ],
#     "Links": {
#         "StartNodeId": "70f7831f-8557-444d-998f-dc6aca8d7074",
#         "TrueNodes": {},
#         "FalseNodes": {},
#         "NextNodes": {},
#     },
#     "AdditionalUsings": "",
#     "AdditionalReferences": [],
#     "Variables": [],
#     "VisualProperties": {
#         "$type": "Ice.Lib.Bpm.Model.VisualPropertiesStorage, Ice.Lib.Bpm.Shared",
#         "ElementX": 10,
#         "ElementY": 10,
#         "Ice.UI.Bpm.Widgets.CustomCodeActionPluginInstanceCounter": 6,
#         "ExitLink": {
#             "$type": "Ice.Lib.Bpm.Model.LinkProperties, Ice.Lib.Bpm.Shared",
#             "SourceConnectorId": 10,
#             "DestinationConnectorId": 7,
#             "Points": ["125,55", "145,55", "265,55", "265,130", "285,130"],
#         },
#     },
# }
# }