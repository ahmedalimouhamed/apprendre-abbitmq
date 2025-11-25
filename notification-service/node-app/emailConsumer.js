const amqp = require('amqplib');

async function main(){
    try{
        const connection = await amqp.connect("amqp://admin:admin@localhost:5672");
        const channel = await connection.createChannel();

        const exchangeName = 'node-notifications';
        const queueName = "node_email_queue";

        await channel.assertExchange(exchangeName, "direct", {durable: true});
        await channel.assertQueue(queueName, {durable: true});

        const routingKeys = ['mail.info', 'mail.warning', 'mail.error'];

        for (const key of routingKeys){
            await channel.bindQueue(queueName, exchangeName, key);
        }

        console.log("[x] Waiting for email messages...");

        channel.consume(queueName, msg => {
            if(msg){
                console.log(`[EMAIL] Received (${msg.fields.routingKey}): ${msg.content.toString()}`);
                channel.ack(msg);
            }
        });
    }catch(error){
        console.error(error);
    }
}

main();