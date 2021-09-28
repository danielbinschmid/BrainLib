<template>
    <v-container>
        <v-row v-for="(value, index) in values" :key="index + paramId" class="input-row">
            <input-box
                :paramType="paramType"
                :value="value"
                :disabled="freeze"
                @input="onChangedValue(index, $event)"
                @submit="onAddDefault(index + 1)"
                :label="paramType"
                required
                class="input-box mx-3"
                ref="listInputBox"
            />
            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn
                        icon
                        @click="onRemove(index)"
                        :disabled="freeze"
                        v-bind="attrs"
                        v-on="on"
                        class="mr-3"
                    >
                        <v-icon> mdi-close-thick </v-icon>
                    </v-btn>
                </template>
                <span>remove</span>
            </v-tooltip>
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

/**
 * Handles the parameter value input for one configuration parameter.
 */
export default class InputBoxHandler extends Vue {

    /**
     * Parameter type of the config param
     */
    @Prop()
    private paramType!: ConfigType;

    @Prop()
    private paramId!: string;
    
    /**
     * The specified values of the config param.
     */
    @Prop({ default: () => [] })
    private values!: any[];

    /**
     * If freezed, change functionality is blocked
     */
    @Prop()
    private freeze!: boolean;

    /**
     * Adds a new placeholder parameter value to the config param
     */
    async onAddDefault(index = this.values.length): Promise<void> {
        if (!this.freeze) {
            this.$emit("addedValue", [undefined, index]);
            await this.$nextTick();
            (this.$refs.listInputBox as Vue[])[index].$el.querySelector("input")?.focus();
        }
    }

    /**
     * Changes a parameter value of the config param
     * @param index the index of the parameter value
     * @param value the new value
     */
    onChangedValue(index: number, value: string): void {
        this.$emit("changedValue", { index: index, value: value });
    }

    /**
     * Removes a parameter value.
     * @param index - the index of the parameter to be removed
     */
    onRemove(index: number): void {
        console.log("remove in input box handler with index " + String(index));
        if (!this.freeze) {
            if (this.values.length > 1) {
                this.$emit("removeValue", index);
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
.input-box {
    flex: 1 1 0;
}
.input-row {
    align-items: center;
}
</style>