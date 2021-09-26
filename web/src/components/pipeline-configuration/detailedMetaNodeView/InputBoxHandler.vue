<template>
    <v-container>
        <v-row v-for="(value, index) in values" :key="index + paramId">
            <input-box
                :paramType="paramType"
                :value="value"
                :disabled="freeze"
                @input="onChangedValue(index, $event)"
                :label="paramType"
                prependIcon="mdi-checkbox-blank-circle-outline"
                filled
                required
                class="flex-grow-1 mx-3"
            />
        </v-row>
        <v-row :style="{ margin: '0px' }">
            <v-col> </v-col>
        </v-row>
        <v-row :style="{ margin: '0px' }">
            <v-col>
                <div class="middle">
                    <v-tooltip bottom>
                        <template v-slot:activator="{ on, attrs }">
                            <v-btn
                                icon
                                @click="onAddDefault()"
                                :disabled="freeze"
                                color="blue"
                                v-bind="attrs"
                                v-on="on"
                            >
                                <v-icon large>
                                    mdi-shape-rectangle-plus
                                </v-icon>
                            </v-btn>
                        </template>
                        <span>add</span>
                    </v-tooltip>
                </div>
            </v-col>

            <v-col>
                <div class="middle">
                    <v-tooltip bottom>
                        <template v-slot:activator="{ on, attrs }">
                            <v-btn
                                icon
                                @click="onRemove()"
                                :disabled="freeze"
                                v-bind="attrs"
                                v-on="on"
                            >
                                <v-icon> mdi-close-thick </v-icon>
                            </v-btn>
                        </template>
                        <span>remove last</span>
                    </v-tooltip>
                </div>
            </v-col>
        </v-row>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import InputBox from "@/components/input-box/InputBox.vue";
import { ConfigType } from "@/data/ConfigData";
import { ParamValue } from "@/data/ConfigData";
@Component({
    name: "input-box-handler",
    components: { InputBox },
})
export default class InputBoxHandler extends Vue {
    @Prop()
    private noValues!: number;

    @Prop()
    private paramId!: string;

    @Prop()
    private paramType!: ConfigType;

    @Prop({default: () => []})
    private values!: string[];

    @Prop()
    private freeze!: boolean;

    onAddDefault(): void {
        if (!this.freeze) {
            switch (this.paramType) {
                case ConfigType.INT: {
                    this.$emit("addedValue", undefined);
                    break;
                }
                case ConfigType.FLOAT: {
                    this.$emit("addedValue", undefined);
                    break;
                }
                case ConfigType.STRING: {
                    this.$emit("addedValue", undefined);
                    break;
                }
                case ConfigType.BOOL: {
                    this.$emit("addedValue", undefined);
                    break;
                }
                default: {
                    this.$emit("addedValue", undefined);
                    break;
                }
            }
        }
    }

    onChangedValue(index: number, value: string): void {
        this.$emit("changedValue", { index: index, value: value });
    }
    onRemove(): void {
        if (!this.freeze) {
            if (this.values.length > 1) {
                this.$emit("removeLastValue");
            }
        }
    }
}
</script>

<style scoped>
.middle {
    width: fit-content;
    margin: auto;
}
</style>