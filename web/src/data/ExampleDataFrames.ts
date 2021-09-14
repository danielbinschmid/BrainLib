import * as api from "../data/api";


export function getSimpleExampleDataFrame(): api.DataFrame{
    return {
        "id": 1,
        "data": [
            {
                "a": 1,
                "b": 1,
                "x": 3,
                "y": 4,
                "metric": 10
            },
            {
                "a": 2,
                "b": 1,
                "x": 3,
                "y": 4,
                "metric": 10
            },
            {
                "a": 3,
                "b": 1,
                "x": 3,
                "y": 4,
                "metric": 10
            },
            {
                "a": 1,
                "b": 2,
                "x": 5,
                "y": 5,
                "metric": 15
            },
            {
                "a": 2,
                "b": 2,
                "x": 5,
                "y": 5,
                "metric": 15
            },
            {
                "a": 3,
                "b": 2,
                "x": 5,
                "y": 5,
                "metric": 15
            },
            {
                "a": 1,
                "b": 1,
                "x": 4,
                "y": 6,
                "metric": 15
            },
            {
                "a": 1,
                "b": 1,
                "x": 3,
                "y": 6,
                "metric": 15
            }
        ],
        "dataType": 
            {
                "a": "Int",
                "b": "Int",
                "x": "Int",
                "y": "Int",
                "metric": "Int"
            }
        
    }
}
export function getExampleDataFrame(): api.DataFrame{
    return {
        "id": 1,
        "data": [
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.9922977301178141,
                "classifcation_hits": 7231
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.8663720847435873,
                "classifcation_hits": 4187
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.9434050533333669,
                "classifcation_hits": 3396
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.5084952339751143,
                "classifcation_hits": 7063
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 42.85929956569674,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 25.17917198009052,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.07311253963997788,
                "classifcation_hits": 8897
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.4621753253258639,
                "classifcation_hits": 6803
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.7489108850243226,
                "classifcation_hits": 11897
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.45250867373928527,
                "classifcation_hits": 8385
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 1.7394769265921006,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 49.49212482782389,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.08153565613055425,
                "classifcation_hits": 7007
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.7361386262854567,
                "classifcation_hits": 1515
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.30872389140398127,
                "classifcation_hits": 9935
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.9522203259535261,
                "classifcation_hits": 8436
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 17.66476546913981,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 49.992451466334735,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.539385645422305,
                "classifcation_hits": 9477
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.9528846228327925,
                "classifcation_hits": 11932
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.060325315040286154,
                "classifcation_hits": 4949
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.21208582858641678,
                "classifcation_hits": 3813
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 53.08935698178735,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 48.12647899263363,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.8391560327043007,
                "classifcation_hits": 9509
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.25594033651605375,
                "classifcation_hits": 1743
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.8917510923986187,
                "classifcation_hits": 44
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.7960597913034699,
                "classifcation_hits": 2725
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 31.585896389621436,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 59.965297494737214,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.9986646228523126,
                "classifcation_hits": 11144
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.9866351237911019,
                "classifcation_hits": 9312
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.38088332067035535,
                "classifcation_hits": 5823
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.26609628806880037,
                "classifcation_hits": 7881
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 21.074425263198787,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 59.347180607640276,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.2943952029099266,
                "classifcation_hits": 1843
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.9921224226272477,
                "classifcation_hits": 5997
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.43320715389370346,
                "classifcation_hits": 7759
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": 2,
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.07065394718400286,
                "classifcation_hits": 2553
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 17.977132549921862,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 26.22792601755867,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.29221642614964227,
                "classifcation_hits": 10227
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Japanese",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.16456959857523745,
                "classifcation_hits": 4148
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Japanese",
                "task_exec_time": "",
                "classification_acc": 0.45367193078857226,
                "classifcation_hits": 5623
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "Korean",
                "l:estimated_lang": "Korean",
                "task_exec_time": "",
                "classification_acc": 0.18961359052575522,
                "classifcation_hits": 10475
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 17.015801902774342,
                "classification_acc": "",
                "classifcation_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 39.24307623792829,
                "classification_acc": "",
                "classifcation_hits": ""
            }
        ],
        dataType: {
            "c:VSA": "String",
            "c:dimension": "Int",
            "c:encoding": "String",
            "c:n-gram": "Int",
            "meta_node": "String",
            "l:gold_truth_lang": "String",
            "l:estimated_lang": "String",
            "task_exec_time": "Float",
            "classification_acc": "Float",
            "classifcation_hits": "Int",
        }
    }
}