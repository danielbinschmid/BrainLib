<template>
    <div :style="{width: canvasWidth + 'px'}">
        <v-hover v-slot="{ hover }">
            <v-btn v-if="!folded" @click="fold()"
                class="meta-node-configuration"
                :style="{ height: '60px'}">   
                <v-row>
                        <v-col v-for="i in noArrows" :key="i">
                            <v-icon 
                            :large="hover? true : false">
                                mdi-chevron-down
                            </v-icon>  
                            <v-icon 
                            :large="hover? true : false">
                                mdi-chevron-up
                            </v-icon>  
                        </v-col>
                </v-row>  
            </v-btn>
        </v-hover>
        
        <v-card v-if="folded"
            class="meta-node-configuration">   
            <v-hover v-slot="{ hover }">
                <v-btn class="fold-symbol2" @click="fold2()" :style="{width: '100%'}">
                    <v-row>
                        <v-col v-for="i in noArrows" :key="i">
                            <v-icon 
                            color="blue"
                            :large="hover? true : false">
                                mdi-chevron-down
                            </v-icon>  
                        </v-col>
                    </v-row>
                    
                </v-btn>
            </v-hover>
            <v-row>
                <v-col>
                </v-col>
            </v-row>
            <v-row>
                <v-col v-for="(paramId, index) in paramIds" :key="paramId">
                   <!--
                    -->
                    <v-card class="input-box-handler">
                        <v-card-title>
                            {{paramId}}
                        </v-card-title>
                        <input-box-handler
                        :noValues="paramValues[index]" 
                        :paramId="paramId"
                        :paramType="paramTypes[index]"
                        :paramDefaultValue="paramDefaultValues[index]"
                        :values="valuesForParams[index]"
                        :freeze="freeze"
                        @addedValue="addValue($event, index)"
                        @changedValue="changedValue($event, index)"
                        @removeLastValue="removeLastValue(index)"/>
                    </v-card>
                </v-col>
            </v-row>
            <v-row>
                <v-col>
                </v-col>
            </v-row>

            <v-hover v-slot="{ hover }">
                <v-btn class="fold-symbol2" @click="fold2()" :style="{width: '100%'}">
                    <v-row>
                        <v-col v-for="i in noArrows" :key="i">
                            <v-icon 
                            color="blue"
                            :large="hover? true : false">
                                mdi-chevron-up
                            </v-icon>  
                        </v-col>
                    </v-row>
                    
                </v-btn>
            </v-hover>
        </v-card>
    </div>
</template>


<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";
import InputBoxHandler from "./InputBoxHandler.vue";
import {ConfigType } from '@/data/ConfigData';
import {ParamValue} from '@/data/ConfigData';
@Component({
    name: "meta-node-config",
    components:  {InputBoxHandler},
})
export default class MetaNodeConfig extends Vue {
    private xOffsets!: number[];

    @Prop()
    private canvasWidth!: number;

    @Prop()
    private paramIds!: string[]

    @Prop()
    private paramTypes!: ConfigType[]

    @Prop()
    private paramDefaultValues!: string[]

    @Prop()
    private valuesForParams!: any[]

    @Prop()
    private freeze!: boolean;

    private paramValues: number[] = []
    private folded = false;
    private containerWidth = 1000;
    private noArrows = this.paramIds.length;
    mounted(): void {
        for(var paramId of this.paramIds) {
            this.paramValues.push(1);
        }
    }
    fold(): void {
        this.folded = !this.folded;
        this.$emit("folded", this.folded);
    }

    fold2(): void {
        this.folded = !this.folded;
        this.$emit("folded", this.folded);
    }

    addValue(newValue: string, paramIndex: number ): void {
        if (!this.freeze) {
            this.$emit("addValue", [paramIndex,newValue]);
        }
        
    }

    changedValue(newValue: ParamValue, paramIndex: number ): void {
        this.$emit("changedValue", [paramIndex, newValue]);
    }

    removeLastValue(index: number): void {
        if (!this.freeze) {
            this.$emit("removeLastValue", index);
        }
        
    }
}
</script>

<style scoped>
.meta-node-configuration{
    position: relative;
    min-width: none;
    display: inline-block;
    width:100%;
}

.fold-symbol {
    margin: auto;
    margin-left: auto;
    margin-right: auto;
}

.fold-symbol2 {
    left: 0%;
}

.meta-node-configuration .fold-symbol-bottom {
    position: absolute;
    left: 50%;
    bottom: 0;
}

.input-box-handler {
    border: blue;
}

.width30 {
    max-width: 30%;
}
</style>