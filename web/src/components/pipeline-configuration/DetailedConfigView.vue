<template>
    <v-container class="no-margin">
		<!--	
        <div class="left">
            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn icon @click="goBack()" v-bind="attrs" v-on="on">
                        <v-icon x-large> mdi-page-previous-outline </v-icon>
                    </v-btn>
                </template>

                <span>back</span>
            </v-tooltip>
        </div>
		-->
        <v-card class="title-card">
            <v-card-title class="justify-center">
                {{ meta_node_id }}
            </v-card-title>
        </v-card>

        <v-row v-for="i in 2" :key="i">
            <v-col> </v-col>
        </v-row>
        <div class="horizontal" id="container-width">
            <v-row no-gutters>
                <v-col> </v-col>
            </v-row>
            <v-row v-for="(no, index) in no_configs" :key="index + 'id'">
                <v-col class="indent-col">
                    <v-divider> </v-divider>
                    <div class="indent">
                        {{
                            configurations_per_config[index] +
                            instancesText(configurations_per_config[index])
                        }}
                    </div>
                    <div class="indent">
                        <v-tooltip bottom>
                            <template v-slot:activator="{ on, attrs }">
                                <v-btn
                                    :disabled="freeze"
                                    icon
                                    @click="insertConfig(index)"
                                    v-bind="attrs"
                                    v-on="on"
                                >
                                    <v-icon> mdi-table-row-plus-after </v-icon>
                                </v-btn>
                            </template>
                            <span>insert new</span>
                        </v-tooltip>
                        <v-tooltip bottom>
                            <template v-slot:activator="{ on, attrs }">
                                <v-btn
                                    :disabled="freeze"
                                    icon
                                    @click="copyConfig(index)"
                                    v-bind="attrs"
                                    v-on="on"
                                >
                                    <v-icon> mdi-content-copy </v-icon>
                                </v-btn>
                            </template>
                            <span>copy</span>
                        </v-tooltip>
                        <v-tooltip bottom>
                            <template v-slot:activator="{ on, attrs }">
                                <v-btn
                                    :disabled="freeze"
                                    icon
                                    @click="removeConfig(index)"
                                    v-bind="attrs"
                                    v-on="on"
                                >
                                    <v-icon> mdi-close-thick </v-icon>
                                </v-btn>
                            </template>
                            <span>delete</span>
                        </v-tooltip>
                    </div>
                </v-col>
                <v-col class="inline-col">
                    <div :style="{ width: config_param_width + 'px' }">
                        <meta-node-config
                            :param_ids="param_ids"
                            :param_types="param_types"
                            :param_default_values="default_param_values"
                            :values_for_params="
                                values_for_params_for_configs[index]
                            "
                            :freeze="freeze"
                            @addValue="addValue(...$event, index)"
                            @changedValue="changedValue(...$event, index)"
                            @removeLastValue="removeLastValue($event, index)"
                        />
                    </div>
                </v-col>
            </v-row>
            <v-row>
                <v-col class="indent-col">
                    <v-divider> </v-divider>
                    <div class="indent">
                            {{
                                totalConfigurations +
                                instancesText(totalConfigurations)
                            }}
                        </div>
                </v-col>
                <v-col class="inline-col">
                    <add-new-config
                        :canvasWidth="getWidth()"
                        @add="appendConfig()"
                    />
                </v-col>
            </v-row>
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import MetaNodeConfig from "./detailed_meta_node_view/MetaNodeConfig.vue";
import { ConfigType, ParamValue } from "@/data/ConfigData";
import AddNewConfig from "./overview_view/AddNewConfig.vue";

@Component({
    name: "detailed-config-view",
    components: {
        MetaNodeConfig,
        AddNewConfig,
    },
})
export default class DetailedConfigView extends Vue {
    private config_param_width = 0;
    private param_proportion = 0.25;

    @Prop()
    private param_ids!: string[];

    @Prop()
    private param_types!: ConfigType[];

    @Prop()
    private default_param_values!: string[];

    @Prop()
    private no_configs!: number;

    @Prop()
    private meta_node_id!: string;

    @Prop()
    private meta_node_index!: number;

    @Prop()
    private values_for_params_for_configs!: any[];

    @Prop()
    private configurations_per_config!: number[];

    @Prop()
    private totalConfigurations!: number;

    @Prop()
    private freeze!: boolean;


    getWidth(): number {
        var summed_width = Math.ceil(
            this.param_ids.length * this.param_proportion * window.innerWidth
        );
        if (summed_width > window.innerWidth) {
            return summed_width;
        } else {
            return window.innerWidth * 0.8;
        }
    }

    mounted(): void {
        this.$nextTick(() => {
            this.config_param_width = this.getWidth();
        });
    }

    created(): void {
        window.addEventListener("resize", this.onResize);
    }
    destroyed(): void {
        window.removeEventListener("resize", this.onResize);
    }

    onResize(): void {
        this.config_param_width = this.getWidth();
    }
    goBack(): void {
        this.$emit("goBack", true);
    }

    addValue(
        param_index: number,
        new_value: string,
        config_index: number
    ): void {
        this.$emit(
            "addValue",
            param_index,
            config_index,
            this.meta_node_index,
            new_value
        );
    }

    changedValue(
        param_index: number,
        new_value: ParamValue,
        config_index: number
    ) {
        this.$emit(
            "changedValue",
            param_index,
            config_index,
            this.meta_node_index,
            new_value
        );
    }

    removeLastValue(param_index: number, config_index: number): void {
        this.$emit(
            "removeLastValue",
            param_index,
            config_index,
            this.meta_node_index
        );
    }

    instancesText(num: number): string {
        if (num != 1) {
            return " instances";
        } else {
            return " instance";
        }
    }

    appendConfig(): void {
        if (!this.freeze) {
            this.$emit("appendConfig");
        }
    }

    insertConfig(index: number) {
        this.$emit("insertConfig", index);
    }

    copyConfig(index: number) {
        this.$emit("copyConfig", index);
    }

    removeConfig(index: number) {
        this.$emit("removeConfig", index);
    }
}
</script>

<style>
.left {
    position: fixed;
}

.no-margin {
    max-width: none;
}

.title-card {
    margin-left: auto;
    margin-right: auto;
    max-width: 20%;
}

.config-param {
    display: inline-block;
    position: relative;
}

.horizontal {
    width: 100%;
    white-space: nowrap;
}

.col {
    display: inline-block;
    width: 5%;
}

.divider {
    color: blue;
}
</style>