<template>
    <div class="mx-5 mt-3">
        <configure-template v-if="loaded"
        :meta_nodes="meta_nodes"
        :freeze="freeze"
        :pipeline_config_set= "pipeline_config_set"
        :pipelineId="pipelineId"/>
        <div v-if="!loaded">
            loading..
        </div>
    </div>
</template>



<script lang="ts">
import Vue from "vue";
import { Component, Watch, Prop } from "vue-property-decorator";
import ConfigureTemplate from "../components/pipeline-configuration/ConfigureTemplate.vue";
import {ConfigType } from '@/data/ConfigData';
import {MetaNode, ConfigParam } from '@/data/ConfigData';
import * as api from "@/data/api";
import { getMetaPipelineConfigSchema, getExecution} from "@/api";
@Component({
    name: "ConfigureFreeze",
    components:  {
        ConfigureTemplate
    },
})

export default class ConfigureFreeze extends Vue {

    private pipelineId!: string;

    private pipeline_config_set: api.MetaPipelineConfigSet | null = null;

    private freeze = true;

    private loaded = false;
    private meta_nodes: MetaNode[] =  []


    convertToMetaNodeList(pipeline_schema: api.MetaPipelineConfigSchema): void {
        for (let node_schema of pipeline_schema.metaNodeConfigSchemas) {
            let params: ConfigParam[] = []
            
            for (let param_id of Object.keys(node_schema.configSchema)){
                let converted_type: ConfigType;
                switch(node_schema.configSchema[param_id].type) { 
                    case "int": { 
                        converted_type = ConfigType.INT
                        break; 
                    } 
                    case "str": {
                        converted_type = ConfigType.STRING
                        break;
                    } 
                    case "float": { 
                        converted_type = ConfigType.FLOAT
                        break;
                    } 
                    case "bool": { 
                        converted_type = ConfigType.BOOL
                        break; 
                    } 
                    case "List[int]": { 
                        converted_type = ConfigType.INT_LIST
                        break; 
                    } 
                    case "List[str]": {
                        converted_type = ConfigType.STRING_LIST
                        break;
                    } 
                    case "List[float]": { 
                        converted_type = ConfigType.FLOAT_LIST
                        break;
                    } 
                    case "List[bool]": { 
                        converted_type = ConfigType.BOOL_LIST
                        break; 
                    } 
                    default: { 
                        //TODO: raise error
                        console.log("ERROR: type not specified.")
                        converted_type = ConfigType.BOOL
                    } 
                }    
                params.push({param_id: node_schema.configSchema[param_id].identifier, type: converted_type, default_value: node_schema.configSchema[param_id].defaultValue})
            }
            this.meta_nodes.push({id:node_schema.id, params: params})
        }
    }

    /**
     * Pipeline id from route
     */
    private get executionId(): string {
        return this.$route.params.id;
    }

    async mounted(): Promise<void> {
        const execution = await getExecution(this.executionId);
        if (execution != undefined) {
            this.pipeline_config_set = execution.metaPipelineConfigSet;
            this.pipelineId = execution.metaPipelineID;
        }
        const schema = await getMetaPipelineConfigSchema(this.pipelineId);
        if (schema != undefined) {
            this.convertToMetaNodeList(schema);
            this.loaded = true;
        }
    }  

}
</script>