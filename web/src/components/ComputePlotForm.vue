<template>
    <div>
        <v-form>
            <v-container fluid>
                <v-card class="pa-md-4 mx-auto">
                    <v-row>
                        <v-col
                            class="shrink"
                            xl="3"
                            lg="4"
                            md="6"
                            sm="12"
                            xs="12"
                        >
                            <input-renderer
                                @currentValue="typeOfPlotInput = $event"
                                :formInput="typeOfPlotOptions"
                            />

                            <div
                                v-for="(
                                    input, index
                                ) in selectedFormInputs.default"
                                :key="index"
                            >
                                <input-renderer
                                    v-if="
                                        selectedFormInputs.default.length > 0 &&
                                        input.visible
                                    "
                                    @currentValue="changeChildVisibility"
                                    :formInput="input"
                                />
                            </div>
                        </v-col>
                        <v-col
                            class="shrink"
                            xl="3"
                            lg="4"
                            md="6"
                            sm="12"
                            xs="12"
                        >
                            <div
                                v-for="(
                                    input, index
                                ) in selectedFormInputs.otherMetrics"
                                :key="index"
                            >
                                <input-renderer
                                    v-if="
                                        selectedFormInputs.otherMetrics.length >
                                            0 && input.visible
                                    "
                                    @currentValue="changeChildVisibility"
                                    :formInput="input"
                                />
                            </div>
                        </v-col>
                    </v-row>
                    <v-row>
                        <v-col>
                            <v-btn color="accent" @click="compute"
                                >Compute</v-btn
                            >
                        </v-col>
                    </v-row>
                </v-card>
            </v-container>
        </v-form>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Prop, Watch } from "vue-property-decorator";
import Component from "vue-class-component";
import { IFormInput } from "../data/FormInput";
import { FormType } from "../components/FormType";
//import { PlotType } from "../components/PlotType";
import InputRenderer from "../components/InputRenderer.vue";
import * as api from "../data/api";
//import { getDataFrame } from "../components/util";

/**
 * Main component of the plots' form for the users input in Web UI.
 */
@Component({
    name: "ComputePlotForm",
    components: {
        InputRenderer,
    },
})
export default class ComputePlotForm extends Vue {
    /**
     * At the moment, the compute button adds a new example plot.
     * (Compute a new plot, depending on the users input.)
     */
    @Prop({ type: Function })
    compute!: void;

    //??? How do I know the ID of the data frame to be rendered? ???
    private dataFrameID: number | null = null;
    private dataFrame: api.DataFrame | null = null;

    private selectedFormInputs: {
        default: IFormInput[];
        otherMetrics: IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
    };
    private typeOfPlotInput: IFormInput = {
        name: "Type of Plot",
        type: FormType.AUTOCOMPLETE,
        default: true,
        model: "",
        visible: true,
        parent: false,
        depends: null,
        condition: null,
        label: "Type of Plot",
        items: ["Line Chart", "Bar-Chart", "Scatter", "Pie"],
    };

    /**
     * Getter for the available form inputs and controls.
     *
     * @returns the default list and the list of other metrics
     *          with the form inputs available for the current
     *          selected type of plot
     */
    get formInputs(): {
        default: IFormInput[];
        otherMetrics: IFormInput[];
    } {
        return this.selectedFormInputs;
    }

    /**
     * Getter for the available types of plots.
     *
     * @returns the IFormInput with type of plot
     */
    get typeOfPlotOptions(): IFormInput {
        return this.typeOfPlotInput;
    }

    /**
     * Change the visibility of the corresponding child form inputs.
     *
     * @param parent of the child form inputs
     */
    changeChildVisibility(parent: IFormInput): void {
        let childInputs: IFormInput[] = this.getChildInputs(parent);

        for (let input of childInputs) {
            if (input.condition == parent.model && input.condition != null) {
                input.visible = true;
            } else {
                input.visible = false;
            }
        }
    }

    /**
     * Get the child form inputs of the parent.
     * 
     * @param parent of the child form inputs
     * @returns the IFormInput list of child form inputs
     */
    getChildInputs(parent: IFormInput): IFormInput[] {
        let childInputs: IFormInput[] = [];
        if (parent.parent) {
            if (parent.default) {
                childInputs = this.getFormInputByDepends(
                    this.formInputs.default,
                    parent.name
                );
            } else {
                childInputs = this.getFormInputByDepends(
                    this.formInputs.otherMetrics,
                    parent.name
                );
            }
        }
        return childInputs;
    }

    /**
     * Get a specific form input by name.
     *
     * @param inputs the available form inputs and controls
     * @param name the name of the form input to get
     * @returns the IFormInput or null if there is none with this name
     */
    getFormInput(inputs: IFormInput[], name: string): IFormInput | null {
        let formInput = null;
        for (let input of inputs) {
            if (input.name == name) {
                formInput = input;
            }
        }
        return formInput;
    }

    /**
     * Get a specific form input by depends.
     * ("depends" is the form input / parent on which
     * the other form input / child depends on. This input form / parent
     * has an impact on the other input form / child which depends on it.)
     *
     * @param inputs the available form inputs and controls
     * @param depends on a specific form input
     * @returns the list of IFormInput / Children
     */
    getFormInputByDepends(
        inputs: IFormInput[],
        depends: string | null
    ): IFormInput[] {
        let formInput = [];
        for (let input of inputs) {
            if (input.depends == depends && input.depends != null) {
                formInput.push(input);
            }
        }
        return formInput;
    }

    /**
     * Defines the form for line charts.
     */
    getLineChartInputs(): {
        default: IFormInput[];
        otherMetrics: IFormInput[];
    } {
        return {
            default: [
                {
                    name: "x-Axis Metric",
                    type: FormType.AUTOCOMPLETE,
                    default: true,
                    model: "",
                    visible: true,
                    parent: false,
                    depends: null,
                    condition: null,
                    label: "x-Axis Metric",
                    items: ["Dimension", "Training Size", "n"],
                },
                {
                    name: "y-Axis Metric",
                    type: FormType.AUTOCOMPLETE,
                    default: true,
                    model: "",
                    visible: true,
                    parent: false,
                    depends: null,
                    condition: null,
                    label: "y-Axis Metric",
                    items: ["Accuracy", "Similarity", "Probability (%)"],
                },
            ],
            otherMetrics: [
                {
                    name: "Metric to Compare",
                    type: FormType.AUTOCOMPLETE,
                    default: false,
                    model: "",
                    visible: true,
                    parent: true,
                    depends: null,
                    condition: null,
                    label: "Metric to Compare",
                    items: ["VSA", "n", "bit"],
                },
                {
                    name: "VSAs",
                    type: FormType.CHECKBOX_GROUP,
                    default: false,
                    model: [],
                    visible: false,
                    parent: false,
                    depends: "Metric to Compare",
                    condition: "VSA",
                    items: ["BSC", "MAP-B", "HRR", "FHRR", "..."],
                },
            ],
        };
    }

    /**
     * Changes the displayed form, depending on the selected type of plot.
     */
    @Watch("typeOfPlotOptions.model")
    selectFormType(): void {
        if (this.typeOfPlotOptions.model == "Line Chart") {
            this.selectedFormInputs = this.getLineChartInputs();
        } else {
            this.selectedFormInputs = {
                default: [],
                otherMetrics: [],
            };
        }
    }

    /**
     * Determines the data frame which should be explored on the Web UI.
     
    async determineDataFrame(): Promise<void> {
        if (this.dataFrameID != null) {
            this.dataFrame = await getDataFrame(this.dataFrameID);
        }
    }
    */
}
</script>