<template>
    <div class="mx-5 mt-3">
        <configure-template v-if="loaded"
        :metaNodes="metaNodes"
        :freeze="freeze"
        :pipelineConfigSet= "pipelineConfigSet"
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

    private pipelineConfigSet: api.MetaPipelineConfigSet | null = null;

    private freeze = true;

    private loaded = false;
    private metaNodes: MetaNode[] =  []


    convertToMetaNodeList(pipelineSchema: api.MetaPipelineConfigSchema): void {
        for (let nodeSchema of pipelineSchema.metaNodeConfigSchemas) {
            let params: ConfigParam[] = []
            
            for (let paramId of Object.keys(nodeSchema.configSchema)){
                let convertedType: ConfigType;
                switch(nodeSchema.configSchema[paramId].type) { 
                    case "int": { 
                        convertedType = ConfigType.INT
                        break; 
                    } 
                    case "str": {
                        convertedType = ConfigType.STRING
                        break;
                    } 
                    case "float": { 
                        convertedType = ConfigType.FLOAT
                        break;
                    } 
                    case "bool": { 
                        convertedType = ConfigType.BOOL
                        break; 
                    } 
                    case "List[int]": { 
                        convertedType = ConfigType.INTLIST
                        break; 
                    } 
                    case "List[str]": {
                        convertedType = ConfigType.STRINGLIST
                        break;
                    } 
                    case "List[float]": { 
                        convertedType = ConfigType.FLOATLIST
                        break;
                    } 
                    case "List[bool]": { 
                        convertedType = ConfigType.BOOLLIST
                        break; 
                    } 
                    default: { 
                        //TODO: raise error
                        console.log("ERROR: type not specified.")
                        convertedType = ConfigType.BOOL
                    } 
                }    
                params.push({paramId: nodeSchema.configSchema[paramId].identifier, type: convertedType, defaultValue: nodeSchema.configSchema[paramId].defaultValue})
            }
            this.metaNodes.push({id:nodeSchema.id, params: params})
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
            this.pipelineConfigSet = execution.metaPipelineConfigSet;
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