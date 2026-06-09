import os

CONFIG_FILE_PATH = os.path.expanduser("~/.epictl.json")
CONFIG_FILE_DEFAULT = {
    "active_config": None,
    "configs": []
}

VALID_ENTITY_TYPES = {
    "boms": "bom",
    "bom": "bom",
    "bpms": "bpm",
    "bpm": "bpm",
    "table": "table",
    "tables": "table",
}

HOME_DIR = os.path.expanduser("~")
CWD = os.path.join("..", os.getcwd())

MANIFEST_DIRECTORY = os.path.join(HOME_DIR, "projects", "epictl", "manifests")

BODY_CODE_FILE_PATH = os.path.join(HOME_DIR, "projects", "epictl", "bodyCode.cs")
BODY_TEMPLATE_FILE_PATH = os.path.join(HOME_DIR, "projects", "epictl", "bodyTemplate.xml")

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

INITIAL_BPM_BOM_UPDATE_CONFIG = {
    "BitFlag": 0,
    "Body": None,
    "BpMethodCode": "", #update
    "CGCCode": None,
    "Company": "165371",
    "CompilerDiagnostics": "",
    "Description": "",
    "DirectiveGroup": "WBC",
    "DirectiveID": "2ed382de-4264-40e0-a0fb-9907ba7d31dc", #update
    "DirectiveType": 1,
    "DisplayOrder": 0,
    "IsEnabled": False,
    "IsProtected": False,
    "IsUpToDate": True,
    "Name": "PLACEHOLDER", # update with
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

INITIAL_BPM_BOM_UPDATE_CONFIG_KEYS = ["BpMethodCode", "DirectiveID"]


NOT_IN_MANIFEST = ["DirectiveID", "DirectiveType", "BpMethodCode", "Body", "Thumbnail", "SysRevID", "SysRowID"]

METHOD_KEYS_TO_KEEP = ["BpMethodCode", "SysRowID"]

BPM_KEYS_TO_KEEP = ["BpMethodCode", "DirectiveID", "DirectiveType", "Name", "IsEnabled"]

BODY_NODE_ID = "bfbc84b6-14df-4950-9c41-e3a39c680268" # used below

BODY_PAYLOAD = {
    "Version": 3,
    "Nodes": [
        {
            "$type": "Ice.Lib.Bpm.Model.DirectiveStep, Ice.Lib.Bpm.Shared",
            "VisualProperties": {
                "$type": "Ice.Lib.Bpm.Model.VisualPropertiesStorage, Ice.Lib.Bpm.Shared",
                "ElementX": 275,
                "ElementY": 120,
                "ExitLink": {
                    "$type": "Ice.Lib.Bpm.Model.LinkProperties, Ice.Lib.Bpm.Shared"
                }
            },
            "Id": "bfbc84b6-14df-4950-9c41-e3a39c680268",
            "DisplayName": "Execute Custom Code 0",
            "Action": {
                "$type": "Ice.Lib.Bpm.Model.Actions.CustomCodeAction, Ice.Lib.Bpm.Shared",
                "ValidationState": 1,
                "ExecutionRule": 2,
                "PrimaryTable": "ds.OrderHed",

                "Code": ""

            }
        }
    ],
    "Links": {
        "StartNodeId": "bfbc84b6-14df-4950-9c41-e3a39c680268",
        "TrueNodes": {},
        "FalseNodes": {},
        "NextNodes": {}
    },
    "AdditionalReferences": [],
    "Variables": [],
    "VisualProperties": {
        "$type": "Ice.Lib.Bpm.Model.VisualPropertiesStorage, Ice.Lib.Bpm.Shared",
        "ElementX": 10,
        "ElementY": 10,
        "Ice.UI.Bpm.Widgets.CustomCodeActionPluginInstanceCounter": 1,
        "ExitLink": {
            "$type": "Ice.Lib.Bpm.Model.LinkProperties, Ice.Lib.Bpm.Shared",
            "SourceConnectorId": 10,
            "DestinationConnectorId": 7,
            "Points": [
                "125,55",
                "145,55",
                "260,55",
                "260,165",
                "280,165"
            ]
        }
    }
}

CODE_VALIDATION_FUNCTION_DEFINITION = {
    "FunctionKind": 0,
    "Target": {
        "kind": 0,
        "id": "Erp.BO.SalesOrder.MasterUpdate", #update
        "alias": "Erp.BO.SalesOrder.MasterUpdate", #update
        "productCode": {
            "value": "Erp"
        },
        "name": "SalesOrder", #update
        "method": "MasterUpdate", #update
        "hasRootTransaction": False
    },
    "SupportsAdvancedFeatures": True,
    "SupportsDbAccessInCode": 0,
    "DebugMode": False,
    "Arguments": [
        {
            "Name": "lCheckForOrderChangedMsg",
            "TypeName": "System.Boolean",
            "Direction": 0,
            "Kind": 1
        },
        {
            "Name": "lcheckForResponse",
            "TypeName": "System.Boolean",
            "Direction": 0,
            "Kind": 1
        },
        {
            "Name": "cTableName",
            "TypeName": "System.String",
            "Direction": 0,
            "Kind": 1
        },
        {
            "Name": "iCustNum",
            "TypeName": "System.Int32",
            "Direction": 0,
            "Kind": 1
        },
        {
            "Name": "iOrderNum",
            "TypeName": "System.Int32",
            "Direction": 0,
            "Kind": 1
        },
        {
            "Name": "lweLicensed",
            "TypeName": "System.Boolean",
            "Direction": 0,
            "Kind": 1
        },
        {
            "Name": "lContinue",
            "TypeName": "System.Boolean",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "cResponseMsg",
            "TypeName": "System.String",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "cCreditShipAction",
            "TypeName": "System.String",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "cDisplayMsg",
            "TypeName": "System.String",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "cCompliantMsg",
            "TypeName": "System.String",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "cResponseMsgOrdRel",
            "TypeName": "System.String",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "cAgingMessage",
            "TypeName": "System.String",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "cShipByDateMessage",
            "TypeName": "System.String",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "cNeedByDateMessage",
            "TypeName": "System.String",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "cMsgTypeSaleable",
            "TypeName": "System.String",
            "Direction": 1,
            "Kind": 1
        },
        {
            "Name": "ds",
            "Type": {
                "wellknownType": 2,
                "namespace": "Erp.Tablesets",
                "name": "SalesOrderTableset", #update
                "assembly": "Erp.Contracts.BO.SalesOrder", #update
                "options": 2,
                "elementType": None,
                "genericArguments": None
            },
            "TypeName": "Erp.Tablesets.SalesOrderTableset", #update
            "Direction": 2,
            "Kind": 2
        }
    ],
    "LocalVariables": [],
    "CustomReferences": [],
    "CustomUsings": "",
    "EfxLibrary": None,
    "EfxCurrentFunctionId": "a4c80128-4474-487f-af2b-2835d87869db" #update
}


# NOT SURE IF USING THIS 
# BODY_TEMPLATE = """<?xml version=\"1.0\" encoding=\"utf-8\"?>
# <DirectiveDefinition2 AdditionalUsings=\"\" Version=\"3\" xmlns=\"clr-namespace:Ice.Lib.Bpm.Model;assembly=Ice.Lib.Bpm.Shared\" xmlns:icbb=\"clr-namespace:Ice.Contracts.BO.BpMethod;assembly=Ice.Contracts.BO.BpMethod\" xmlns:ilbma=\"clr-namespace:Ice.Lib.Bpm.Model.Actions;assembly=Ice.Lib.Bpm.Shared\" xmlns:scg=\"clr-namespace:System.Collections.Generic;assembly=System.Private.CoreLib\" xmlns:x=\"http://schemas.microsoft.com/winfx/2006/xaml\">
# <DirectiveDefinition2.AdditionalReferences>
# <scg:List x:TypeArguments=\"icbb:ReferencesGroup\" Capacity=\"0\" />
# </DirectiveDefinition2.AdditionalReferences>
# <DirectiveDefinition2.Nodes>
# <x:Reference>__ReferenceID0</x:Reference>
# </DirectiveDefinition2.Nodes>
# <DirectiveDefinition2.StartNode>
# <DirectiveStep Next=\"{x:Null}\" x:Name=\"__ReferenceID0\" DisplayName=\"Execute Custom Code 1\" Id=\"54d05ba1-4937-4ac0-a4db-2a5ca20b903b\">
# <DirectiveStep.Action>
# <ilbma:CustomCodeAction Code=\"//example&#xD;&#xA;int val = 1;&#xD;&#xA;int val2 = 2;\" ExecutionRule=\"OnceForAllMatching\" Id=\"0\" IsAsync=\"False\" PrimaryTable=\"ds.OrderHed\" RecordMode=\"Nothing\" TerminateOnError=\"False\" ValidationState=\"Valid\" />
# </DirectiveStep.Action>
# <DirectiveStep.VisualProperties>
# <VisualPropertiesStorage>
# <x:Int64 x:Key=\"ElementX\">240</x:Int64>
# <x:Int64 x:Key=\"ElementY\">120</x:Int64>
# <LinkProperties x:Key=\"ExitLink\" DestinationConnectorId=\"-1\" SourceConnectorId=\"-1\" />
# </VisualPropertiesStorage>
# </DirectiveStep.VisualProperties>
# </DirectiveStep>
# </DirectiveDefinition2.StartNode>
# <DirectiveDefinition2.Variables>
# <scg:List x:TypeArguments=\"DirectiveVariable2\" Capacity=\"0\" />
# </DirectiveDefinition2.Variables>
# <DirectiveDefinition2.VisualProperties>
# <VisualPropertiesStorage>
# <x:Int64 x:Key=\"ElementX\">10</x:Int64>
# <x:Int64 x:Key=\"ElementY\">10</x:Int64>
# <x:Int64 x:Key=\"Ice.UI.Bpm.Widgets.CallBpmDataFormActionPluginInstanceCounter\">1</x:Int64>
# <x:Int64 x:Key=\"Ice.UI.Bpm.Widgets.CustomCodeActionPluginInstanceCounter\">2</x:Int64>
# <LinkProperties x:Key=\"ExitLink\" DestinationConnectorId=\"7\" SourceConnectorId=\"10\">
# <LinkProperties.Points>
# <Point>125,55</Point>
# <Point>145,55</Point>
# <Point>225,55</Point>
# <Point>225,165</Point>
# <Point>245,165</Point>
# </LinkProperties.Points>
# </LinkProperties>
# </VisualPropertiesStorage>
# </DirectiveDefinition2.VisualProperties>
# </DirectiveDefinition2>"""


# TABLE CONSTANTS ----------------------------------------------------------------------------------------
TABLE_CONTEXT_HEADER = {
  "Context": {
    "BpmData": [
      {
        "Password": "",
        "ButtonValue": 0,

        "Character01": "",
        "Character02": "",
        "Character03": "",
        "Character04": "",
        "Character05": "",
        "Character06": "",
        "Character07": "",
        "Character08": "",
        "Character09": "",
        "Character10": "",
        "Character11": "",
        "Character12": "",
        "Character13": "",
        "Character14": "",
        "Character15": "",
        "Character16": "",
        "Character17": "",
        "Character18": "",
        "Character19": "",
        "Character20": "",

        "Number01": 0.0,
        "Number02": 0.0,
        "Number03": 0.0,
        "Number04": 0.0,
        "Number05": 0.0,
        "Number06": 0.0,
        "Number07": 0.0,
        "Number08": 0.0,
        "Number09": 0.0,
        "Number10": 0.0,
        "Number11": 0.0,
        "Number12": 0.0,
        "Number13": 0.0,
        "Number14": 0.0,
        "Number15": 0.0,
        "Number16": 0.0,
        "Number17": 0.0,
        "Number18": 0.0,
        "Number19": 0.0,
        "Number20": 0.0,

        "Date01": None,
        "Date02": None,
        "Date03": None,
        "Date04": None,
        "Date05": None,
        "Date06": None,
        "Date07": None,
        "Date08": None,
        "Date09": None,
        "Date10": None,

        "Checkbox01": False,
        "Checkbox02": False,
        "Checkbox03": False,
        "Checkbox04": False,
        "Checkbox05": False,
        "Checkbox06": False,
        "Checkbox07": False,
        "Checkbox08": False,
        "Checkbox09": False,
        "Checkbox10": False,

        "ShortChar01": "",
        "ShortChar02": "",
        "ShortChar03": "",
        "ShortChar04": "",
        "ShortChar05": "",
        "ShortChar06": "",
        "ShortChar07": "",
        "ShortChar08": "",
        "ShortChar09": "",
        "ShortChar10": "",

        "SysRowID": "5a808092-da33-4405-bdb9-b437d05c2cd9",
        "RowMod": "",
        "SpecifiedProperties": "AAAAAAAAAAAAAQ==",
        "UserDefinedColumns": {}
      }
    ],

    "CallStack": [],
    "CallState": [],
    "Client": [
      {
        "ClientType": "Kinetic",
        "ProcessId": "ErpBpmStudioHome",
        "AssemblyName": "Erp.ErpBpmStudioHome",
        "CustomizationId": "",
        "CurrentUserId": "samsmith",
        "CurrentCompany": "165371",
        "CurrentPlant": "MfgSys",
        "CGCCode": "",
        "SysRowID": "00000000-0000-0000-0000-000000000000",
        "RowMod": "",
        "SpecifiedProperties": "AAA=",
        "UserDefinedColumns": {}
      }
    ],

    "ClientHandler": [],
    "InfoMessage": [],
    "ExtensionTables": []
  }
}

TABLE_KEYS_TO_KEEP = ["BpMethodCode", "SysRowID"]


INITIAL_BPM_TABLE_UPDATE_CONFIG = {
    "DirectiveID": "",
    "Source": "DB",
    "BpMethodCode": "",
    "DirectiveType": 1,
    "Name": "PLACEHOLDER",
    "Order": 10,
    "IsEnabled": False,
    "ReenterMax": 1000,
    "PreventDeadloops": False,
    "VisibilityScope": 0,
    "Company": "165371",
    "DirectiveGroup": "",
    "IsUpToDate": True,
    "CGCCode": None,
    "Body": None,
    "Thumbnail": None,
    "SysRevID": 0,
    "SysRowID": "00000000-0000-0000-0000-000000000000",
    "Description": None,
    "IsProtected": False,
    "DisplayOrder": 0,
    "CompilerDiagnostics": "",
    "BitFlag": 0,
    "RowMod": "A",
}

INITIAL_BPM_TABLE_UPDATE_CONFIG_KEYS = ["BpMethodCode", "DirectiveID"]

BP_TABLE_METHOD_TEMPLATE = {
    "AdvTracing": False,
    "BitFlag": 0,
    "BpMethodCode": "", #update
    "BusinessObject": "", #update
    "DebugMode": False,
    "Description": None,
    "Disabled": False,
    "DumpSources": False,
    "HasBaseProcessing": False,
    "HasOutdatedDirectives": False,
    "HasPostProcessing": True,
    "HasPreProcessing": True,
    "HasRootTransaction": False,
    "IsMDRSEnabled": True,
    "Name": "Update",
    "ObjectNS": "",
    "RowMod": "",
    "SignatureStatus": 1,
    "Source": "DB",
    "SysRevID": -1, #update
    "SysRowID": "", #update
    "SystemCode": "", #update
    "SystemFlag": False,
    "Version": None,
}

BP_TABLE_METHOD_TEMPLATE_KEYS = ["BpMethodCode", "BusinessObject", "SysRevID", "SysRowID", "SystemCode"]
BPM_TABLE_UPDATE_DIR_TEMPLATE = {
    "BitFlag": 0,
    "Body": None,
    "BpMethodCode": "", #update
    "CGCCode": None,
    "Company": "165371",
    "CompilerDiagnostics": "",
    "Description": "", #update
    "DirectiveGroup": "",
    "DirectiveID": "", #update
    "DirectiveType": 1,
    "DisplayOrder": 0,
    "IsEnabled": False,
    "IsProtected": False,
    "IsUpToDate": True,
    "Name": "", #update
    "Order": 10,
    "PreventDeadloops": False,
    "ReenterMax": 1000,
    "RowMod": "A",
    "Source": "DB",
    "SysRevID": 0,
    "SysRowID": "00000000-0000-0000-0000-000000000000",
    "Thumbnail": None,
    "VisibilityScope": 0,
}


TABLE_CODE_VALIDATION_FUNCTION_DEFINITION = {
     "FunctionKind": 2,

    "Target": {
        "kind": 1,
        "id": "Erp.BOLHead.Update",  # update
        "alias": "ERP.BOLHead",      # update
        "productCode": {
            "value": "Erp"
        },
        "name": "BOLHead",           # update
        "method": "",                # update
        "hasRootTransaction": False
    },

    "SupportsAdvancedFeatures": True,
    "SupportsDbAccessInCode": 0,
    "DebugMode": False,

    "Arguments": [
        {
            "Name": "ttBOLHead", #update
            "Type": {
                "name": "BOLHead", #update
                "extension": False,
                "typeName": (
                    "System.Collections.Generic.List"
                    "<Erp.Bpm.TempTables.BOLHeadTempRow>" #update
                ),
                "rowTypeName": "Erp.Bpm.TempTables.BOLHeadTempRow", #update
                "linqRowTypeName": "Erp.Tables.BOLHead", #update

                "columns": [], #update

                "keyColumns": [39] #update
            },

            "TypeName": "@EFTABLE@",
            "Direction": 2,
            "Kind": 3
        }
    ],

    "LocalVariables": [],
    "CustomReferences": [],
    "CustomUsings": "",
    "EfxLibrary": None,

    "EfxCurrentFunctionId": (
        "dbb25eea-54d0-4cf3-88d1-1f61f04ef657"  # update (try without first)
    )
}