<template>
    <div :style="{ width: canvasWidth + 'px' }">
        <v-hover v-slot="{ hover }">
            <v-btn
                v-if="!folded"
                @click="fold()"
                class="meta-node-configuration"
                :style="{ height: '60px' }"
            >
                <v-row>
                    <v-col v-for="i in noArrows" :key="i">
                        <v-icon :large="hover ? true : false">
                            mdi-chevron-down
                        </v-icon>
                        <v-icon :large="hover ? true : false">
                            mdi-chevron-up
                        </v-icon>
                    </v-col>
                </v-row>
            </v-btn>
        </v-hover>

        <v-card v-if="folded" class="meta-node-configuration" outlined color="transparent">
            <div v-if="!isHeader">
                <v-hover v-slot="{ hover }">
                    <v-btn
                        class="fold-symbol2"
                        @click="fold()"
                        :style="{ width: '100%' }"
                    >
                        <v-row>
                            <v-col v-for="i in noArrows" :key="i">
                                <v-icon color="blue" :large="hover ? true : false">
                                    mdi-chevron-down
                                </v-icon>
                            </v-col>
                        </v-row>
                    </v-btn>
                </v-hover>
                <v-row>
                    <v-col> </v-col>
                </v-row> 
            </div>
            <v-row>
                <v-col v-for="(paramId, index) in paramIds" :key="paramId">
                    <v-card class="input-box-handler">
                        <v-card-title
                        class="justify-center">
                            {{ paramId }}
                        </v-card-title>
                        <input-box-handler v-if="!isHeader"
                            :paramId="paramId"
                            :paramType="paramTypes[index]"
                            :paramDefaultValue="paramDefaultValues[index]"
                            :values="valuesForParams[index]"
                            :freeze="freeze"
                            @addedValue="addValue(...$event, index)"
                            @changedValue="changedValue($event, index)"
                            @removeValue="removeValue($event, index)"
                        />
                    </v-card>
                </v-col>
            </v-row>

            <div v-if="!isHeader">
                <v-row>
                    <v-col> </v-col>
                </v-row>

                <v-hover v-slot="{ hover }">
                    <v-btn
                        class="fold-symbol2"
                        @click="fold()"
                        :style="{ width: '100%' }"
                    >
                        <v-row>
                            <v-col v-for="i in noArrows" :key="i">
                                <v-icon color="blue" :large="hover ? true : false">
                                    mdi-chevron-up
                                </v-icon>
                            </v-col>
                        </v-row>
                    </v-btn>
                </v-hover>
            </div>
        </v-card>
    </div>
</template>


<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";
import InputBoxHandler from "./InputBoxHandler.vue";
import { ConfigType } from "@/data/ConfigData";
import { ParamValue } from "@/data/ConfigData";
@Component({
    name: "meta-node-config",
    components: { InputBoxHandler },
})

export default class MetaNodeConfig extends Vue {

    /**
     * The width of the component.
     */
    @Prop()
    private canvasWidth!: number;

    @Prop()
    private isHeader!: boolean;

    /**
     * The ids of the configuration parameter of the meta node.
     */
    @Prop()
    private paramIds!: string[];

    /**
     * Types of the configuration parameter
     */
    @Prop()
    private paramTypes!: ConfigType[];

    /**
     * default values of the configuration parameter
     */
    @Prop()
    private paramDefaultValues!: string[];

    /**
     * Contains all current values for the configuration parameter
     */
    @Prop()
    private valuesForParams!: any[];

    /**
     * Block edit functionalities if freezed
     */
    @Prop()
    private freeze!: boolean;

    private paramValues: number[] = [];

    /**
     * Information whether the component is folded
     */
    private folded = false;

    /**
     * Number of arrows shown on the fold bar
     */
    private noArrows = this.paramIds.length;

    /**
     * Called on mount
     */
    mounted(): void {
        if (this.isHeader) {
            this.folded = true;
        }
        for (var paramId of this.paramIds) {
            this.paramValues.push(1);
        }
    }

    /**
     * Folds or unfolds the component, respectively
     */
    fold(): void {
        this.folded = !this.folded;
        this.$emit("folded", this.folded);
    }

    /**
     * Adds a new parameter value
     * @param newValue the new value
     * @param paramIndex the index of the configuration parameter
     * @param insertIndex where to insert the new value
     */
    addValue(newValue: any, insertIndex: number, paramIndex: number): void {
        if (!this.freeze) {
            this.$emit("addValue", [paramIndex, newValue, insertIndex]);
        }
    }

    /**
     * Changes a parameter value
     * @param newValue the parameter value with its index
     * @param paramIndex the index of the config param
     */
    changedValue(newValue: ParamValue, paramIndex: number): void {
        this.$emit("changedValue", [paramIndex, newValue]);
    }

    /**
     * Removes a parameter value
     * @param paramValueIndex the index of the config value, regarding the other values of the config parameter
     * @param paramIndex the index of the config param
     */
    removeValue(paramValueIndex: number, paramIndex: number): void {
        if (!this.freeze) {
            this.$emit("removeValue", [paramIndex, paramValueIndex]);
        }
    }
}
</script>

<style scoped>
.meta-node-configuration {
    position: relative;
    min-width: none;
    display: inline-block;
    width: 100%;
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