import * as api from "../data/api";


export function getSimpleExampleDataFrame(): api.DataFrame{
    return {
        "id": "1",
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
                "a": "int",
                "b": "int",
                "x": "int",
                "y": "int",
                "metric": "int"
            }
        
    }
}
export function getExampleDataFrame(): api.DataFrame{
    return {
        "id": "1",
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
                "classification_hits": 7231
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
                "classification_hits": 4187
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
                "classification_hits": 3396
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
                "classification_hits": 7063
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 2.1897694873057194,
                "classification_acc": "",
                "classification_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 14.435632876732342,
                "classification_acc": "",
                "classification_hits": ""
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
                "classification_hits": 8897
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
                "classification_hits": 6803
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
                "classification_hits": 11897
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
                "classification_hits": 8385
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 58.33846687075904,
                "classification_acc": "",
                "classification_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 3.0526528505944683,
                "classification_acc": "",
                "classification_hits": ""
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
                "classification_hits": 7007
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
                "classification_hits": 1515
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
                "classification_hits": 9935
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
                "classification_hits": 8436
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 44.548450111240996,
                "classification_acc": "",
                "classification_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 57.45046030450525,
                "classification_acc": "",
                "classification_hits": ""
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
                "classification_hits": 9477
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
                "classification_hits": 11932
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
                "classification_hits": 4949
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
                "classification_hits": 3813
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 19.9275890144856,
                "classification_acc": "",
                "classification_hits": ""
            },
            {
                "c:VSA": "BSC",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 28.259349238498125,
                "classification_acc": "",
                "classification_hits": ""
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
                "classification_hits": 9509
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
                "classification_hits": 1743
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
                "classification_hits": 44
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
                "classification_hits": 2725
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 9.647896057664811,
                "classification_acc": "",
                "classification_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 58.656286892953545,
                "classification_acc": "",
                "classification_hits": ""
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
                "classification_hits": 11144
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
                "classification_hits": 9312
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
                "classification_hits": 5823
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
                "classification_hits": 7881
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 38.30942529898505,
                "classification_acc": "",
                "classification_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 10000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 12.431328543491176,
                "classification_acc": "",
                "classification_hits": ""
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
                "classification_hits": 1843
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
                "classification_hits": 5997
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
                "classification_hits": 7759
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
                "classification_hits": 2553
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 50.652114854550874,
                "classification_acc": "",
                "classification_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "n-gram",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 40.8943493733984,
                "classification_acc": "",
                "classification_hits": ""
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
                "classification_hits": 10227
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
                "classification_hits": 4148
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
                "classification_hits": 5623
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
                "classification_hits": 10475
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "classification",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 33.50911896030106,
                "classification_acc": "",
                "classification_hits": ""
            },
            {
                "c:VSA": "MAPI",
                "c:dimension": 5000,
                "c:encoding": "HoloGN",
                "c:n-gram": "",
                "meta_node": "encoding",
                "l:gold_truth_lang": "",
                "l:estimated_lang": "",
                "task_exec_time": 31.718944035720988,
                "classification_acc": "",
                "classification_hits": ""
            }
        ],
        dataType: {
            "c:VSA": "str",
            "c:dimension": "int",
            "c:encoding": "str",
            "c:n-gram": "int",
            "meta_node": "str",
            "l:gold_truth_lang": "str",
            "l:estimated_lang": "str",
            "task_exec_time": "float",
            "classification_acc": "float",
            "classification_hits": "int",
        }
    }
}